"""
FastAPI server — exposes the LangChain/LangGraph agent via REST + SSE streaming.

Endpoints:
  POST /chat          — send a message, get a full response
  POST /chat/stream   — send a message, stream tokens back via SSE
  POST /clear         — clear conversation memory
  GET  /health        — health check
"""

import asyncio
import json
import os
from typing import AsyncGenerator, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from agent import build_agent, run_agent, clear_memory, DEFAULT_THREAD_ID

load_dotenv()

app = FastAPI(title="LangChain AI Agent API", version="1.0.0")

# CORS — allow all origins for local dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Single shared agent instance (holds conversation memory)
agent = build_agent()


# ── Request / Response models ──────────────────────────────────────────────────

class ChatRequest(BaseModel):
    message: str
    thread_id: str = DEFAULT_THREAD_ID


class ClearRequest(BaseModel):
    thread_id: str = DEFAULT_THREAD_ID


class ChatResponse(BaseModel):
    response: str
    steps: list[dict] = []


# ── Routes ─────────────────────────────────────────────────────────────────────

@app.get("/health")
async def health():
    return {"status": "ok", "model": os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")}


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    """Send a message and receive the full response at once."""
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")
    try:
        result = await asyncio.to_thread(run_agent, agent, req.message, req.thread_id)
        return ChatResponse(response=result["output"], steps=result["steps"])
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/chat/stream")
async def chat_stream(req: ChatRequest):
    """Stream the agent response via Server-Sent Events."""
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    async def event_generator() -> AsyncGenerator[str, None]:
        try:
            # Run agent in a thread (blocking call)
            result = await asyncio.to_thread(run_agent, agent, req.message, req.thread_id)

            # Send tool steps first
            for step in result.get("steps", []):
                step_data = json.dumps({
                    "type": "step",
                    "tool": step["tool"],
                    "input": str(step["input"]),
                    "output": str(step["output"]),
                })
                yield f"data: {step_data}\n\n"
                await asyncio.sleep(0)

            # Stream final answer word-by-word for a typing effect
            words = result["output"].split(" ")
            for i, word in enumerate(words):
                chunk = word if i == 0 else " " + word
                token_data = json.dumps({"type": "token", "content": chunk})
                yield f"data: {token_data}\n\n"
                await asyncio.sleep(0.025)

            yield f"data: {json.dumps({'type': 'done'})}\n\n"

        except Exception as e:
            error_data = json.dumps({"type": "error", "message": str(e)})
            yield f"data: {error_data}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.post("/clear")
async def clear(req: ClearRequest):
    """Clear the agent's conversation memory."""
    clear_memory(agent, req.thread_id)
    return {"status": "memory cleared"}


# ── Serve built React frontend ────────────────────────────────────────────────

import pathlib
frontend_dist = pathlib.Path("frontend/dist")
if frontend_dist.is_dir():
    # Serve static assets (JS, CSS, images) - must be mounted BEFORE catch-all routes
    app.mount("/assets", StaticFiles(directory="frontend/dist/assets"), name="assets")
    
    # Serve index.html for root
    @app.get("/")
    async def serve_frontend():
        return FileResponse("frontend/dist/index.html")
else:
    @app.get("/")
    async def serve_frontend():
        return {"message": "Frontend not built. Run: cd frontend && npm run build"}


# ── Dev runner ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="0.0.0.0", port=8001, reload=True)
