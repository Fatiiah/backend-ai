from fastapi import Depends
from app.database import get_db
from app.models import Conversation, Message
from app.services.ai import generate_conversation_title


def get_or_create_conversation(user_id: str, conversation_id: str, db = Depends(get_db)):
    """
    If conversation_id is provided, verify it exists and belongs to the user
    If conversation_id is None (first_message), return None to signal a new conversation is needed
    """

    if conversation_id:
        conversation = db.query(Conversation).filter_by(
            id=conversation_id, user_id=user_id
        ).first()
        if not conversation:
            raise ValueError(
                "Conversation not found or does not belong to the user."
            )
        return conversation
    return None

def create_new_conversation(user_id: str, first_message: str, db=Depends(get_db)):
    title = generate_conversation_title(first_message)
    conversation = Conversation(user_id=user_id, title=title)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation

def save_message(conversation_id: str, role: str, content: str, tokens_used: int, db=Depends(get_db)):
    message = Message(
        conversation_id=conversation_id, 
        role=role,
        content=content,
        tokens_used=tokens_used
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return message