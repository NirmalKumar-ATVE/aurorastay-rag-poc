# AuroraStay Policy Assistant – RAG POC

* `backend_files/`  – Flask API (`POST /v1/answer`), serialised Chroma vector DB, Dockerfile
* `frontend_files/` – Streamlit UI for hotel staff, Dockerfile

## Run in GitHub Codespaces
```bash
# Backend (first build downloads the models, ~10-15 min)
cd backend_files && docker build -t aurorastay-backend . && docker run -d -p 5000:5000 --name backend aurorastay-backend
# Ports tab -> port 5000 -> Port Visibility -> Public; copy the forwarded address

# Frontend
cd ../frontend_files && docker build -t aurorastay-frontend .
docker run -d -p 8501:8501 -e BACKEND_URL=https://<codespace-name>-5000.app.github.dev --name frontend aurorastay-frontend
# Ports tab -> open port 8501 in the browser
```
