from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, get_db
from app.models.chat import ChatMessage
from app.models.user import User
from app.services.ai.qa_service import ask_question, ask_question_stream

router = APIRouter(tags=["chat"])


class ChatRequest(BaseModel):
    question: str


class ChatHistoryRequest(BaseModel):
    conversation_id: str | None = None
    question: str
    answer: str


@router.post("/chat")
async def chat(payload: ChatRequest, current_user: User = Depends(get_current_user)):
    try:
        result = ask_question(payload.question, current_user.organization_id)
    except ValueError:
        return {
            "answer": "No documents are available for answering questions. Please upload and index a document first.",
            "sources": [],
            "organization_id": current_user.organization_id,
        }

    return {
        "answer": result["result"],
        "sources": [
            {"content": doc["page_content"][:200], "source": doc.get("metadata", {}).get("source", "unknown")}
            for doc in result["source_documents"]
        ],
        "organization_id": current_user.organization_id,
    }


@router.post("/stream")
async def stream_chat(payload: ChatRequest, current_user: User = Depends(get_current_user)):
    async def event_stream():
        try:
            async for chunk in ask_question_stream(payload.question, current_user.organization_id):
                yield f"data: {chunk}\n\n"
        except ValueError:
            yield "data: No documents are available for answering questions. Please upload and index a document first.\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/history")
def save_history(
    payload: ChatHistoryRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not payload.question.strip() or not payload.answer.strip():
        raise HTTPException(status_code=400, detail="Question and answer are required")

    conversation_id = payload.conversation_id or f"{current_user.id}-{uuid4().hex}"
    message = ChatMessage(
        question=payload.question.strip(),
        answer=payload.answer.strip(),
        conversation_id=conversation_id,
        user_id=current_user.id,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return {"message_id": message.id, "conversation_id": conversation_id}


@router.get("/history")
def load_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    messages = (
        db.query(ChatMessage)
        .filter(ChatMessage.user_id == current_user.id)
        .order_by(ChatMessage.id.asc())
        .all()
    )
    return [
        {
            "id": message.id,
            "conversation_id": message.conversation_id,
            "question": message.question,
            "answer": message.answer,
        }
        for message in messages
    ]
