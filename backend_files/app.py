"""AuroraStay Policy Assistant – Flask backend (retrieval + grounded generation)."""
import os
import time

from flask import Flask, jsonify, request
from huggingface_hub import hf_hub_download
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from llama_cpp import Llama

import rag_config as cfg

# ---------- Load components once at start-up ----------
embedding_model = HuggingFaceEmbeddings(
    model_name=os.getenv("EMBEDDING_MODEL", cfg.EMBEDDING_MODEL),
    encode_kwargs={"normalize_embeddings": True},
)
vectordb = Chroma(
    collection_name=cfg.COLLECTION_NAME,
    persist_directory=os.getenv("DB_DIR", cfg.DB_DIR),
    embedding_function=embedding_model,
)
model_path = os.getenv("GEN_MODEL_PATH") or hf_hub_download(repo_id=cfg.GEN_REPO, filename=cfg.GEN_FILE)
llm = Llama(
    model_path=model_path,
    n_ctx=4096,
    n_threads=int(os.getenv("N_THREADS", os.cpu_count() or 2)),
    n_gpu_layers=int(os.getenv("N_GPU_LAYERS", 0)),       # CPU by default inside the container
    chat_format="mistral-instruct",
    seed=42,
    verbose=False,
)


def rag(question: str, k: int = cfg.TOP_K, max_tokens: int = 400) -> dict:
    start = time.time()
    docs = vectordb.similarity_search(question, k=k)
    context = "\n\n".join(f"[Excerpt {i}] {d.page_content}" for i, d in enumerate(docs, 1))
    prompt = cfg.PROMPT_TEMPLATE.format(system_prompt=cfg.SYSTEM_PROMPT, context=context, question=question)
    out = llm.create_chat_completion(messages=[{"role": "user", "content": prompt}],
                                     max_tokens=max_tokens, temperature=0.0)
    return {
        "question": question,
        "answer": out["choices"][0]["message"]["content"].strip(),
        "sources": [{"title": d.metadata.get("title"), "page": d.metadata.get("page"),
                     "file": d.metadata.get("source"), "content": d.page_content} for d in docs],
        "latency_s": round(time.time() - start, 2),
    }


# ---------- API ----------
app = Flask(__name__)


@app.get("/")
def health():
    return jsonify({"status": "ok", "service": "AuroraStay Policy Assistant API",
                    "chunks_indexed": vectordb._collection.count()})


@app.post("/v1/answer")
def answer():
    payload = request.get_json(silent=True) or {}
    question = str(payload.get("question", "")).strip()
    if not question:
        return jsonify({"error": "Field 'question' is required."}), 400
    if len(question) > 1000:
        return jsonify({"error": "Question is too long (max 1000 characters)."}), 400
    try:
        k = min(max(int(payload.get("k", cfg.TOP_K)), 1), 10)
    except (TypeError, ValueError):
        return jsonify({"error": "'k' must be an integer."}), 400
    return jsonify(rag(question, k=k))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
