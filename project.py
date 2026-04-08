from fastapi import FastAPI, UploadFile, File, HTTPException
from langchain_huggingface import HuggingFaceEmbeddings
from pydantic import BaseModel,HttpUrl
import shutil
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware 
from langchain_community.document_loaders import PyPDFLoader,WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableParallel, RunnablePassthrough, RunnableLambda

load_dotenv()
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],        
    allow_credentials=True,
    allow_methods=["*"],        
    allow_headers=["*"],        
)

UPLOAD_DIR = "uploaded_docs"
os.makedirs(UPLOAD_DIR, exist_ok=True)

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=os.getenv("GOOGLE_API_KEY"),
    temperature=0.7
)

embedding = HuggingFaceEmbeddings(model_name='sentence-transformers/all-MiniLM-L6-v2')

parser = StrOutputParser()

vectorstore = None

class QueryRequest(BaseModel):
    question: str

class URLRequest(BaseModel):
    url: HttpUrl



from langchain_community.document_loaders import WebBaseLoader
import bs4

from langchain_community.document_loaders import WebBaseLoader, AsyncChromiumLoader
from langchain_community.document_transformers import Html2TextTransformer
import bs4

def process_website(url: str):
    global vectorstore

    docs = []

   
    try:
        loader = WebBaseLoader(
            web_paths=[url],
            bs_kwargs={"parse_only": bs4.SoupStrainer(["p", "h1", "h2", "h3", "article", "main", "li"])},
            header_template={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        )
        docs = loader.load()
    except Exception:
        pass

    
    if not docs or all(len(d.page_content.strip()) < 50 for d in docs):
        try:
            loader = AsyncChromiumLoader([url])
            raw_docs = loader.load()
            transformer = Html2TextTransformer()
            docs = transformer.transform_documents(raw_docs)
        except Exception as e:
            raise ValueError(f"Both static and JS-based loading failed: {e}")

   
    if not docs or all(len(d.page_content.strip()) < 50 for d in docs):
        raise ValueError(
            "Could not extract content. The site may require login, "
            "block all scrapers, or have no readable text."
        )

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)
    vectorstore = FAISS.from_documents(chunks, embedding)
    
def process_pdf(file_path):
    global vectorstore
   

    loader = PyPDFLoader(file_path)
    docs = loader.load()

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    chunks = splitter.split_documents(docs)

    vectorstore = FAISS.from_documents(chunks, embedding)
    


@app.post("/load-website")
async def load_website(request: URLRequest):
    try:
        process_website(str(request.url))
        return {"message": "Website processed successfully"}
    except ValueError as e:
        raise HTTPException(
            status_code=422,
            detail=str(e) + " Note: Login-protected pages (e.g. ChatGPT, Gmail) cannot be scraped."
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    process_pdf(file_path)

    return {"message": "PDF uploaded and processed successfully"}



def format_docs(docs):
    return "\n\n".join(doc.page_content for doc in docs)

def get_rag_chain():
    retriever = vectorstore.as_retriever(
    search_type="mmr",
    search_kwargs={"k": 4, "lambda_mult": 0.5}
    )

    prompt = PromptTemplate(
        template="""
    You are an intelligent assistant.

    Use the context as the primary source.

    Rules:
    1. If answer is clearly in the context → answer from it.
    2. If partially available → combine context + your knowledge.
    3. If NOT in context → say "Not explicitly mentioned in the document" and then answer using general knowledge.
    4. Do NOT hallucinate facts about the document.

    Context:
    {context}

    Question:
    {question}

    Answer:
    """,
        input_variables=["context", "question"]
    )

    rag_chain = (
        RunnableParallel({
            "context": retriever | RunnableLambda(format_docs),
            "question": RunnablePassthrough()
        })
        | prompt
        | llm
        | parser
    )

    return rag_chain

@app.post("/ask")
def ask_question(request: QueryRequest):

    if vectorstore is None:
        return {"error": "No Document uploaded yet"}

    rag_chain = get_rag_chain()
    response = rag_chain.invoke(request.question)

    return {"answer": response}