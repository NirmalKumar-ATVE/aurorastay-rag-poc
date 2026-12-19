FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    HF_HOME=/app/hf_cache \
    TOKENIZERS_PARALLELISM=false

# Compiler toolchain for llama-cpp-python
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r requirements.txt

# Bake the models into the image (embedding model + quantised Mistral-7B-Instruct)
RUN python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('thenlper/gte-large')" \
    && python -c "from huggingface_hub import hf_hub_download; hf_hub_download('TheBloke/Mistral-7B-Instruct-v0.2-GGUF', 'mistral-7b-instruct-v0.2.Q4_K_M.gguf')"

# Application code + serialised vector DB
COPY . .

EXPOSE 5000
CMD ["gunicorn", "--workers", "1", "--threads", "2", "--timeout", "600", "--bind", "0.0.0.0:5000", "app:app"]
