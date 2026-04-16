# 🏛️ Financial Document AI System

![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-316192?style=for-the-badge&logo=postgresql&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)
![Qdrant](https://img.shields.io/badge/Qdrant-f3164c?style=for-the-badge&logo=qdrant&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)

A high-performance, containerized Enterprise Financial Document Intelligence platform. This system utilizes a **Retrieval-Augmented Generation (RAG)** architecture with a deeply integrated Semantic Search engine (via Qdrant & PyTorch Cross-Encoders) wrapped behind a rigorous Role-Based Access Control (RBAC) API shell.

---

## ⚡ Key Features
* **Enterprise Security (RBAC):** Strict JWT-based OAuth2 authentication segregating `ADMIN`, `ANALYST`, `AUDITOR`, and `CLIENT` permission nodes mapping directly natively to Postgres relationships.
* **Vector Ingestion Pipeline:** Natively processes `.pdf` financial shards, chunking, and encoding into `all-MiniLM-L6-v2` dense local matrices.
* **Semantic RAG Search:** Bypasses keyword search by utilizing ML-driven Contextual Querying followed by `ms-marco` Logit-scaled probability reranking (Sigmoid bounded) explicitly for extreme precision.
* **Modular Codebase:** Adheres strictly to Senior Software Engineer paradigms (`routes` → `services` → `repository` models) eliminating local circular dependencies natively.
* **Decoupled Architecture:** Includes a `React + Vite` Glassmorphic Frontend to physically visualize the API nodes natively through proxy-allowed CORS architecture.

---

## 🏗️ Architecture & Stack
- **Backend Framework:** FastAPI (Python 3.10+)
- **Relational Database:** PostgreSQL (SQLAlchemy 2.0 ORM / Alembic structure mapping)
- **Vector Database:** Qdrant (Containerized)
- **Machine Learning Node:** `sentence-transformers` & PyTorch natively handling Semantic Math execution logic
- **Containerization:** Docker Compose mapping bridging native network architectures

---

## 🚀 Local Setup & Installation

### 1. Boot Database Architectures
```bash
docker-compose up -d
```
*This instantly spins up PostgreSQL at port 5432 and the Qdrant DB at port 6333.*

### 2. Configure Python Virtual Environment
```bash
python -m venv venv
.\venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Initialize Credentials
Copy the example environment wrapper variable map:
```bash
cp .env.example .env
```
*(Optionally modify `.env` to map to your system)*

### 4. Boot FastAPI Server
```bash
uvicorn app.main:app --reload
```

---

## 📚 API Architecture Usage
With the server running natively, securely access the fully interactive **Swagger UI** terminal mappings natively here:
👉 **[http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)**

---

## 🤔 Future Scalability Maps (Phase 2)
- **LLM Synthesis:** Attach OpenAI `gpt-4-turbo` dynamically to synthesize the RAG query returns into conversational responses.
- **Microservices Deployment:** Offload the `index_document` Vector chunking node into a Redis/Celery worker Queue to protect the master HTTP Event loop.
- **Cloud Object Storage:** Map physical `storage/` nodes directly onto stateless AWS S3 clusters exclusively tracking `uuid` arrays inside Postgres! 
