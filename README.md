# DocuMind AI — Private Multi-User Document Q&A (RAG)

React + Vite frontend · FastAPI backend · PostgreSQL/SQLite · ChromaDB · OpenAI

## Quick start (local)

### 1. Backend
```bash
cd backend
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r src/requirements.txt
cp ../.env.example ../.env                           # add OPENAI_API_KEY + SECRET_KEY
uvicorn src.main:app --reload --port 8000
```
Run from the `backend/` folder. API docs: http://localhost:8000/docs
- Default DB is SQLite (zero setup). For PostgreSQL set `DATABASE_URL` in `.env`.
- Image OCR needs the Tesseract binary (`sudo apt install tesseract-ocr` / `brew install tesseract` / Windows installer). Scanned-PDF fallback uses it too.
- Without `OPENAI_API_KEY` the app runs in a demo mode (local hashed embeddings, raw passages instead of AI answers).

### 2. Frontend
```bash
cd frontend
npm install
npm run dev        # http://localhost:5173  (proxies /api to :8000)
```

### Docker (Postgres + backend + frontend)
```bash
cp .env.example .env   # fill keys
docker compose up --build   # app at http://localhost:5173
```

## Privacy design
- Every document row, Chroma chunk and chat is tied to `user_id`.
- `user_id` is taken from the validated JWT — never from request bodies.
- Retrieval always filters Chroma by `user_id`; ownership is checked before open / delete / chat access.
- Uploads are stored under `uploads/<user_id>/<random>.ext`, never served publicly; file paths are not returned by the API.

## Pipeline
Upload → extract (PyMuPDF / python-docx / Tesseract OCR) → clean → chunk (800 chars, 150 overlap) → embed → ChromaDB → retrieve top‑5 (user-filtered) → LLM answer + sources.
Status: `pending → processing → ready | failed`.

## API
Auth: `POST /api/auth/register|login|logout`, `GET /api/auth/me`
Documents: `POST /api/documents/upload`, `GET /api/documents/`, `GET /{id}`, `GET /{id}/status`, `DELETE /{id}`, `POST /{id}/retry`
Chats: `POST /api/chats/`, `GET /api/chats/`, `GET /{id}`, `POST /{id}/ask`, `DELETE /{id}`

## Notes
- Chunking uses a built-in recursive splitter (same behaviour as LangChain's RecursiveCharacterTextSplitter) to keep dependencies light; `rag_service.py` is the single place to swap providers.
- Set a strong `SECRET_KEY` before deploying.
