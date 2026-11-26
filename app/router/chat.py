from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.ai import llm_client

router = APIRouter(prefix='/chat', tags=["chat"])

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)

class ChatResponse(BaseModel):
    answer: str
    model: str
    token_used: int

@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest):
    clean_topic = request.message.strip()

    if not request.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty or whitespace."
        )

    result = llm_client(clean_topic)

    return ChatResponse(**result)