"""
SYNAPSE AI — FastAPI Backend
Proxies chat requests to the NVIDIA NIM API using the OpenAI-compatible SDK.
The API key is read from environment variables and never exposed to the frontend.
"""

import os
import time
import logging
from typing import List

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, validator
from openai import OpenAI, APIConnectionError, APIStatusError, RateLimitError, APITimeoutError
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
load_dotenv()

NVIDIA_API_KEY   = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_MODEL     = os.getenv("NVIDIA_MODEL", "meta/llama-3.1-8b-instruct")
NVIDIA_BASE_URL  = "https://integrate.api.nvidia.com/v1"
FRONTEND_ORIGIN  = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
HOST             = os.getenv("HOST", "0.0.0.0")
PORT             = int(os.getenv("PORT", "8000"))

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)-8s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("synapse-ai")

# ---------------------------------------------------------------------------
# NVIDIA NIM client (OpenAI-compatible)
# ---------------------------------------------------------------------------
def get_nvidia_client() -> OpenAI:
    if not NVIDIA_API_KEY or NVIDIA_API_KEY == "nvapi-your-api-key-here":
        raise HTTPException(
            status_code=503,
            detail=(
                "NVIDIA API key is not configured. "
                "Create a .env file in the backend folder and set NVIDIA_API_KEY."
            ),
        )
    return OpenAI(
        base_url=NVIDIA_BASE_URL,
        api_key=NVIDIA_API_KEY,
    )

# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------
app = FastAPI(
    title="SYNAPSE AI API",
    description="Backend proxy for the SYNAPSE AI chatbot powered by NVIDIA NIM.",
    version="1.0.0",
)

def get_allowed_origins() -> list[str]:
    origins = ["http://localhost:5173", "http://127.0.0.1:5173"]
    if FRONTEND_ORIGIN:
        origins.append(FRONTEND_ORIGIN)
    return origins

app.add_middleware(
    CORSMiddleware,
    allow_origins=get_allowed_origins(),
    allow_origin_regex=r"https://.*\.vercel\.app",   # all Vercel preview URLs
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Request / Response models
# ---------------------------------------------------------------------------
class Message(BaseModel):
    role: str = Field(..., pattern="^(user|assistant|system)$")
    content: str = Field(..., min_length=1, max_length=32_000)

class ChatRequest(BaseModel):
    messages: List[Message] = Field(..., min_items=1, max_items=100)
    max_tokens: int = Field(default=1024, ge=1, le=4096)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)

class ChatResponse(BaseModel):
    reply: str
    model: str
    usage: dict

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@app.get("/api/health")
async def health():
    """Returns the service status and which model is configured."""
    key_set = bool(NVIDIA_API_KEY and NVIDIA_API_KEY != "nvapi-your-api-key-here")
    return {
        "status": "ok",
        "model": NVIDIA_MODEL,
        "api_key_configured": key_set,
        "timestamp": int(time.time()),
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Accepts a conversation history and returns the next AI message.
    Maintains full context by forwarding all prior messages to the NVIDIA API.
    """
    client = get_nvidia_client()

    # Build the message list; add a system prompt if none exists
    messages = [m.model_dump() for m in request.messages]
    if not messages or messages[0]["role"] != "system":
        messages.insert(0, {
            "role": "system",
            "content": (
                "You are SYNAPSE AI, an advanced, helpful, and thoughtful AI assistant. "
                "You provide clear, accurate, and well-structured responses. "
                "When showing code, always use markdown code blocks with the language identifier."
            ),
        })

    log.info("Chat request — model=%s  messages=%d", NVIDIA_MODEL, len(messages))

    try:
        completion = client.chat.completions.create(
            model=NVIDIA_MODEL,
            messages=messages,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
        )

        reply = completion.choices[0].message.content or ""
        usage = {
            "prompt_tokens":     completion.usage.prompt_tokens     if completion.usage else 0,
            "completion_tokens": completion.usage.completion_tokens if completion.usage else 0,
            "total_tokens":      completion.usage.total_tokens      if completion.usage else 0,
        }

        log.info("Chat response — tokens=%s", usage.get("total_tokens"))
        return ChatResponse(reply=reply, model=completion.model, usage=usage)

    except RateLimitError:
        log.warning("NVIDIA API rate limit hit")
        raise HTTPException(
            status_code=429,
            detail="Rate limit reached. Please wait a moment and try again.",
        )
    except APITimeoutError:
        log.warning("NVIDIA API request timed out")
        raise HTTPException(
            status_code=504,
            detail="The AI took too long to respond. Please try again.",
        )
    except APIStatusError as e:
        log.error("NVIDIA API status error: %s — %s", e.status_code, e.message)
        if e.status_code == 401:
            raise HTTPException(
                status_code=401,
                detail="Invalid NVIDIA API key. Check your .env file.",
            )
        if e.status_code == 404:
            raise HTTPException(
                status_code=404,
                detail=f"Model '{NVIDIA_MODEL}' not found. Check NVIDIA_MODEL in your .env file.",
            )
        raise HTTPException(
            status_code=502,
            detail=f"NVIDIA API error ({e.status_code}): {e.message}",
        )
    except APIConnectionError:
        log.error("Could not connect to NVIDIA API")
        raise HTTPException(
            status_code=503,
            detail="Could not reach the NVIDIA API. Check your internet connection.",
        )
    except Exception as e:
        log.exception("Unexpected error: %s", e)
        raise HTTPException(status_code=500, detail="An unexpected server error occurred.")


# ---------------------------------------------------------------------------
# Global error handler — returns JSON instead of HTML for 422 Validation errors
# ---------------------------------------------------------------------------
@app.exception_handler(422)
async def validation_exception_handler(request: Request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": "Invalid request data. Check your message format."},
    )


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=HOST, port=PORT, reload=True)
