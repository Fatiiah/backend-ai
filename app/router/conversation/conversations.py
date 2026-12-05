
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from datetime import datetime
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.conversation import Conversation
from app.models.message import Message
from app.database import get_db
from app.dependencies.auth import get_current_user

router = APIRouter(prefix="/conversation", tags=["conversation"])


# -------------------------
# Request and response models
# -------------------------

class ConversationRequestModel(BaseModel):
    title: str = Field(min_length=1)


class ConversationResponseModel(BaseModel):
    message: str
    conversation_id: int


class ConversationListModel(BaseModel):
    id: int
    title: str
    created_at: datetime


class MessageResponseModel(BaseModel):
    id: int
    role: str
    content: str
    tokens_used: int
    created_at: datetime


# -------------------------
# 1. Manually create conversation
# -------------------------

@router.post("/", response_model=ConversationResponseModel)
def create_conversation(
    request: ConversationRequestModel,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    try:
        conversation = Conversation(
            user_id=current_user.id,
            title=request.title
        )

        db.add(conversation)
        db.commit()
        db.refresh(conversation)

        return ConversationResponseModel(
            message="Conversation created successfully.",
            conversation_id=conversation.id
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="An error occurred while creating the conversation."
        )


# -------------------------
# 2. Get all user conversations
# -------------------------

@router.get("/", response_model=list[ConversationListModel])
def get_conversations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversations = db.query(Conversation).filter(
        Conversation.user_id == current_user.id
    ).order_by(Conversation.created_at.desc()).all()

    return conversations


# -------------------------
# 3. Get messages in a conversation
# -------------------------

@router.get(
    "/{conversation_id}/messages",
    response_model=list[MessageResponseModel]
)
def get_conversation_messages(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    messages = db.query(Message).filter(
        Message.conversation_id == conversation_id
    ).order_by(Message.created_at.asc()).all()

    return messages


# -------------------------
# 4. Delete a conversation
# -------------------------

@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    conversation = db.query(Conversation).filter(
        Conversation.id == conversation_id,
        Conversation.user_id == current_user.id
    ).first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Conversation not found."
        )

    try:
        # Delete associated messages first
        db.query(Message).filter(
            Message.conversation_id == conversation_id
        ).delete(synchronize_session=False)

        # Delete the conversation
        db.delete(conversation)
        db.commit()

        return {
            "message": "Conversation deleted successfully."
        }

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="An error occurred while deleting the conversation."
        )

# from fastapi import APIRouter, HTTPException, Depends
# from pydantic import BaseModel
# from app.models.user import User
# from app.models.conversation import Conversation
# from app.database import SessionLocal, get_db
# from sqlalchemy.orm import Session
# from app.dependencies.auth import get_current_user

# router = APIRouter(prefix='/conversation', tags=["conversation"])

# class ConversationRequestModel(BaseModel):
#     title: str

# class ConversationResponseModel(BaseModel):
#     message: str
#     conversation_id: int

# @router.post("/", response_model=ConversationResponseModel)
# def create_conversation(request: ConversationRequestModel, db: Session = Depends(get_db),
#                         current_user: User = Depends(get_current_user)):
#     db = SessionLocal()

#     try:
#         # user = db.query(User).filter(User.id == request.user_id).first()
#         # if not user:
#         #     raise HTTPException(
#         #         status_code=404,
#         #         detail="User not found."
#         #     )
#         conversation = Conversation(
#             user_id=current_user.id, title=request.title)
#         db.add(conversation)
#         db.commit()
#         db.refresh(conversation)

#         return ConversationResponseModel(
#             message="Conversation created successfully.",
#             conversation_id=conversation.id
#         )

#     except Exception as e:
#         db.rollback()
#         raise HTTPException(
#             status_code=500,
#             detail=f"An error occured while creating the conversation: {str(e)}"
#         )
#     finally:
#         db.close()