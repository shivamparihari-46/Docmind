# 📄 DocMind — Chat with PDFs & Websites

DocMind is a **full-stack AI-powered RAG (Retrieval-Augmented Generation) application** that enables users to interact with **PDF documents and websites** using natural language queries.

It combines **FastAPI, LangChain, FAISS, HuggingFace embeddings, and Google Gemini API** to deliver fast, accurate, and context-aware responses.

---

## 🚀 Features

* 📂 Upload and chat with PDF documents
* 🌐 Extract and query content from websites
* 🤖 AI-powered answers using Retrieval-Augmented Generation (RAG)
* ⚡ Fast semantic search with FAISS vector database
* 🧠 Smart fallback when context is missing
* 💬 Modern and responsive chat UI
* 🔄 Supports dynamic (JavaScript-based) websites

---

## 📁 Project Structure

```
RAG_CHAT/
│
├── project.py            # FastAPI backend
├── requirements.txt      # Python dependencies
├── index.html            # Frontend UI
├── .env                  # API keys (ignored)
├── .gitignore            # Git ignore rules
│
├── uploaded_docs/        # Uploaded PDFs (ignored)
├── myenv/                # Virtual environment (ignored)
├── __pycache__/          # Cache files
└── .vscode/              # Editor settings
```

---

## 🧠 Tech Stack

### 🔹 Backend

* FastAPI
* LangChain
* FAISS (Vector Database)
* HuggingFace Embeddings (`all-MiniLM-L6-v2`)
* Google Gemini API

### 🔹 Frontend

* HTML
* CSS
* Vanilla JavaScript

---

## ⚙️ Setup Instructions

### 1️⃣ Clone the repository

```bash
git clone https://github.com/your-username/docmind.git
cd RAG_CHAT
```

---

### 2️⃣ Create Virtual Environment

```bash
python -m venv myenv
```

Activate it:

```bash
# Windows
myenv\Scripts\activate

# Mac/Linux
source myenv/bin/activate
```

---

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

### 4️⃣ Install Playwright (for dynamic websites)

```bash
pip install playwright
playwright install
```

---

### 5️⃣ Setup Environment Variables

Create a `.env` file:

```
GOOGLE_API_KEY=your_google_api_key_here
```

---

## ▶️ Running the Application

### 🔹 Start Backend

```bash
uvicorn project:app --reload
```

Backend will run at:

```
http://127.0.0.1:8000
```

---

### 🔹 Start Frontend

Simply open:

```
index.html
```

in your browser

---

## 📡 API Endpoints

| Endpoint        | Method | Description                 |
| --------------- | ------ | --------------------------- |
| `/upload`       | POST   | Upload and process PDF      |
| `/load-website` | POST   | Load and process website    |
| `/ask`          | POST   | Ask question (RAG response) |

---

## 💡 How It Works

1. User uploads a PDF or enters a website URL
2. Content is extracted and split into chunks
3. Each chunk is converted into embeddings
4. Stored in FAISS vector database
5. On query:

   * Relevant chunks are retrieved (MMR search)
   * Passed to Gemini LLM
   * Final answer generated

---

## ⚠️ Limitations

* Cannot scrape login-protected websites (e.g., Gmail, ChatGPT)
* Requires internet for Gemini API
* Large documents may increase response time

---

## 🔮 Future Improvements

* 📧 Email integration for document ingestion
* 🗄️ Persistent database (ChromaDB / Pinecone)
* ⚡ Backend performance optimization
* 🔐 User authentication
* 📚 Multi-document querying

---

## 🧑‍💻 Author

B.Tech IT Student


