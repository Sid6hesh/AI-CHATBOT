# ⚡ SYNAPSE AI

A full-stack AI chatbot powered by **NVIDIA NIM** (hosted LLM API).

- **Frontend** — React 18 + Vite + Tailwind CSS
- **Backend** — Python FastAPI
- **AI** — NVIDIA NIM via OpenAI-compatible SDK

---

## Project Structure

```
synapse-ai/
├── backend/
│   ├── main.py           ← FastAPI app + NVIDIA API proxy
│   ├── requirements.txt
│   ├── .env.example      ← copy to .env and fill in your key
│   └── .gitignore
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── api/chat.js           ← fetch wrapper (no key exposure)
│   │   ├── hooks/useChat.js      ← chat state
│   │   └── components/           ← UI pieces
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
└── README.md
```

---

## Quick Start

### 1. Get a free NVIDIA API key

1. Go to <https://build.nvidia.com/>
2. Sign in and click **"Get API Key"**
3. Copy the key (starts with `nvapi-…`)

---

### 2. Backend setup

```bash
cd synapse-ai/backend

# Create a virtual environment
python -m venv venv

# Activate it
# Windows PowerShell:
.\venv\Scripts\Activate.ps1
# macOS / Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure your key
copy .env.example .env         # Windows
# cp .env.example .env         # macOS/Linux
```

Open `.env` and set:

```env
NVIDIA_API_KEY=nvapi-your-real-key-here
NVIDIA_MODEL=meta/llama-3.1-8b-instruct
```

Start the backend:

```bash
python main.py
# → Running on http://localhost:8000
```

Verify it works:

```bash
curl http://localhost:8000/api/health
```

---

### 3. Frontend setup

Open a **second terminal**:

```bash
cd synapse-ai/frontend

npm install
npm run dev
# → Local: http://localhost:5173
```

Open <http://localhost:5173> in your browser.

---

## Available Models (NVIDIA NIM free tier)

| Model ID | Notes |
|---|---|
| `meta/llama-3.1-8b-instruct` | Fast, good for most tasks (default) |
| `meta/llama-3.1-70b-instruct` | More capable |
| `mistralai/mistral-7b-instruct-v0.3` | Lightweight |
| `google/gemma-2-9b-it` | Google's Gemma 2 |
| `microsoft/phi-3-mini-128k-instruct` | Long context window |

Browse all models at <https://build.nvidia.com/explore/discover>.

Change the model by editing `NVIDIA_MODEL` in `backend/.env`.

---

## API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/api/health` | Backend + config status |
| `POST` | `/api/chat` | Send messages, get AI reply |

**POST `/api/chat` body:**

```json
{
  "messages": [
    { "role": "user", "content": "Hello!" }
  ],
  "max_tokens": 1024,
  "temperature": 0.7
}
```

---

## Security notes

- The `NVIDIA_API_KEY` lives only in `backend/.env` and is **never** sent to the browser.
- Vite proxies `/api` to the backend in development; there is no key in any JS bundle.
- `.env` is in `.gitignore` — it will never be committed.
