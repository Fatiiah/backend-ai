from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from app.services.ai import llm_client
from app.database import get_db
from app.dependencies.auth import get_current_user
from sqlalchemy.orm import Session
from app.services.chat_service import get_or_create_conversation, create_new_conversation, save_message
from app.models import Message

router = APIRouter(prefix='/chat', tags=["chat"])

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    conversation_id: int | None = None

class ChatResponse(BaseModel):
    answer: str
    model: str
    conversation_id: str
    token_used: int

def _load_history(db: Session, conversation_id: int) -> list[dict]:
    rows = (
        db.query(Message)
        .filter(Message.conversation_id == conversation_id)
        .order_by(Message.id.asc())
        .all()
    )
    return [{"role": row.role, "content": row.content} for row in rows]

@router.post("", response_model=ChatResponse)
def chat(request: ChatRequest, current_user=Depends(get_current_user), db: Session = Depends(get_db)):
    if request.conversation_id is None:
        conversation = create_new_conversation(
            user_id=current_user.id,
            first_message=request.message,
            db=db
        )
    else:
        converation = get_or_create_conversation(
            user_id=current_user.id,
            conversation_id=request.conversation_id,
            db=db
        )
        if conversation is None or conversation.user_id != current_user.id:
            raise HTTPException(
                status_code=404, detail="Conversation not found or access denied"
            )

    history = _load_history(db=db, conversation_id=conversation.id)
    save_message(
        conversation_id=conversation.id,
        role="user",
        content=request.message,
        tokens_used=0, 
        db=db
    )

    llm_response = llm_client(request.message, history=history)

    save_message(
        conversation_id=conversation.id,
        role="assistant",
        content=llm_response["answer"],
        tokens_used=llm_response["tokens_used"],
        db=db
    )

    return ChatResponse(
        answer=llm_response["answer"],
        model=llm_response["model"],
        conversation_id=conversation.id,
        tokens_used=llm_response["tokens_used"]
    )
    # clean_topic = request.message.strip()

    # if not request.message.strip():
    #     raise HTTPException(
    #         status_code=400,
    #         detail="Message cannot be empty or whitespace."
    #     )

    # result = llm_client(clean_topic)

    # return ChatResponse(**result)