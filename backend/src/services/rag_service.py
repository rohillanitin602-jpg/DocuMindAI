"""Embeddings, ChromaDB storage (always filtered by user_id) and answer generation.

Provider is chosen automatically from .env:
  GEMINI_API_KEY set  -> Google Gemini (free tier)
  else OPENAI_API_KEY -> OpenAI
  else                -> offline demo mode
"""
import hashlib
import math
import re
import time

import chromadb
import httpx

from ..utils.settings import settings

_client = None
_openai = None
DIM = 384
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta"
EMBED_DIMS = 768


def provider() -> str:
    if settings.GEMINI_API_KEY:
        return "gemini"
    if settings.OPENAI_API_KEY:
        return "openai"
    return "local"


# ---------------------------------------------------------------- Gemini helpers
def _gemini_post(path: str, payload: dict) -> dict:
    headers = {"x-goog-api-key": settings.GEMINI_API_KEY, "Content-Type": "application/json"}
    last = ""
    for attempt in range(4):
        try:
            r = httpx.post(f"{GEMINI_URL}/{path}", json=payload, headers=headers, timeout=180)
        except httpx.TimeoutException:
            last = "request timed out"
            time.sleep(2 * (attempt + 1))
            continue
        if r.status_code == 200:
            return r.json()
        last = r.text[:300]
        if r.status_code in (429, 500, 503):
            time.sleep(2 * (attempt + 1) ** 2)
            continue
        break
    raise RuntimeError(f"Gemini API error: {last}")


def _gemini_embed(texts: list[str], task: str) -> list[list[float]]:
    model = settings.GEMINI_EMBED_MODEL
    out = []
    for i in range(0, len(texts), 50):
        batch = texts[i:i + 50]
        data = _gemini_post(f"models/{model}:batchEmbedContents", {
            "requests": [{
                "model": f"models/{model}",
                "content": {"parts": [{"text": t}]},
                "taskType": task,
                "outputDimensionality": EMBED_DIMS,
            } for t in batch]
        })
        for e in data["embeddings"]:
            v = e["values"]
            norm = math.sqrt(sum(x * x for x in v)) or 1.0  # normalise (needed for truncated dims)
            out.append([x / norm for x in v])
    return out


def _gemini_answer(system: str, history: list[dict], user_msg: str) -> str:
    contents = [{"role": "user" if m["role"] == "user" else "model", "parts": [{"text": m["content"]}]}
                for m in history[-6:]]
    contents.append({"role": "user", "parts": [{"text": user_msg}]})
    data = _gemini_post(f"models/{settings.GEMINI_CHAT_MODEL}:generateContent", {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.2},
    })
    try:
        return "".join(p.get("text", "") for p in data["candidates"][0]["content"]["parts"]).strip()
    except (KeyError, IndexError):
        return "I couldn't generate an answer for that question (the response was blocked or empty)."


# ---------------------------------------------------------------- OpenAI / local
def _get_openai():
    global _openai
    if _openai is None and settings.OPENAI_API_KEY:
        from openai import OpenAI

        _openai = OpenAI(api_key=settings.OPENAI_API_KEY)
    return _openai


def _local_embed(text: str) -> list[float]:
    """Offline fallback (hashed bag-of-words), demo mode only."""
    vec = [0.0] * DIM
    for tok in re.findall(r"\w+", text.lower()):
        h = int(hashlib.md5(tok.encode()).hexdigest(), 16)
        vec[h % DIM] += 1.0 if (h >> 8) % 2 else -1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def embed(texts: list[str], query: bool = False) -> list[list[float]]:
    p = provider()
    if p == "gemini":
        return _gemini_embed(texts, "RETRIEVAL_QUERY" if query else "RETRIEVAL_DOCUMENT")
    if p == "openai":
        client, out = _get_openai(), []
        for i in range(0, len(texts), 64):
            resp = client.embeddings.create(model=settings.EMBEDDING_MODEL, input=texts[i:i + 64])
            out.extend(d.embedding for d in resp.data)
        return out
    return [_local_embed(t) for t in texts]


# ---------------------------------------------------------------- ChromaDB
def _collection():
    global _client
    if _client is None:
        _client = chromadb.PersistentClient(path=settings.CHROMA_DIR)
    # separate collection per provider (vector sizes differ)
    return _client.get_or_create_collection(f"docs_{provider()}", metadata={"hnsw:space": "cosine"})


def add_chunks(user_id: int, document_id: int, filename: str, chunks: list[dict]) -> int:
    if not chunks:
        return 0
    col = _collection()
    texts = [c["text"] for c in chunks]
    col.add(
        ids=[f"{document_id}-{i}" for i in range(len(chunks))],
        documents=texts,
        embeddings=embed(texts),
        metadatas=[
            {"user_id": user_id, "document_id": document_id, "filename": filename, "page": c["page"]}
            for c in chunks
        ],
    )
    return len(chunks)


def delete_document_vectors(user_id: int, document_id: int):
    _collection().delete(where={"$and": [{"user_id": user_id}, {"document_id": document_id}]})


def retrieve(user_id: int, question: str, document_ids: list[int] | None, k: int | None = None):
    # user_id ALWAYS comes from the validated JWT -> privacy enforced at vector level
    where = {"user_id": user_id}
    if document_ids:
        where = {"$and": [{"user_id": user_id}, {"document_id": {"$in": document_ids}}]}
    res = _collection().query(query_embeddings=embed([question], query=True),
                              n_results=k or settings.TOP_K, where=where)
    return [{"text": d, **m} for d, m in zip(res["documents"][0], res["metadatas"][0])]


# ---------------------------------------------------------------- Answer
SYSTEM_PROMPT = """You are a private document assistant.

Answer the user's question using the provided context.

Rules:
1. Use the supplied context as your primary source.
2. Do not invent information.
3. If the answer is not found in the documents, clearly say you could not find it.
4. Provide concise and useful answers.
5. Cite the document and page number when available."""


def answer(question: str, hits: list[dict], history: list[dict]) -> str:
    if not hits:
        return "I couldn't find anything relevant in your documents. Try uploading a document first."
    context = "\n\n".join(f"[{h['filename']} — page {h['page']}]\n{h['text']}" for h in hits)
    user_msg = f"Context:\n{context}\n\nQuestion:\n{question}"
    p = provider()
    if p == "gemini":
        return _gemini_answer(SYSTEM_PROMPT, history, user_msg)
    if p == "openai":
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history[-6:]
        messages.append({"role": "user", "content": user_msg})
        resp = _get_openai().chat.completions.create(model=settings.LLM_MODEL, messages=messages, temperature=0.2)
        return resp.choices[0].message.content.strip()
    top = "\n\n".join(f"• {h['text'][:350]}…" for h in hits[:3])
    return ("(Demo mode — set GEMINI_API_KEY in .env for AI-written answers.)\n"
            f"Most relevant passages found in your documents:\n\n{top}")