import uuid
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from .rag import SkyppyRAG

app = FastAPI(
    title="Skyppy Customer Support RAG API",
    version="1.0.0",
    description="Grounded FAQ-only RAG assistant for Skyppy Intercity Courier.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

rag_engine = SkyppyRAG()


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)


class HandoffRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=1000)
    customer_note: str = ""


@app.get("/api/health")
def health():
    return {"status": "ok", "faq_count": len(rag_engine.faqs)}


@app.get("/api/faqs")
def list_faqs():
    return {"faqs": rag_engine.faqs}


@app.post("/api/chat")
def chat(req: ChatRequest):
    return rag_engine.answer_question(req.question)


@app.post("/api/handoff")
def request_human_handoff(req: HandoffRequest):
    ticket_id = f"SKY-{uuid.uuid4().hex[:6].upper()}"
    return {
        "status": "queued",
        "ticket_id": ticket_id,
        "message": (
            f"Ticket {ticket_id} created. A Skyppy human support specialist "
            "will join this chat within 2 minutes."
        ),
    }
