from fastapi import FastAPI, HTTPException, Depends
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from app.router import chat, flashcards, quiz, summary
from sqlalchemy.orm import Session
from app.database import get_db
from app.router.auth import register, login
from app.router.conversation import conversations
from app.database import Base, engine


app = FastAPI(
    title="Fast Api",
    description="Testing api for my ai development",
    version="1.0.0",
)

Base.metadata.create_all(bind=engine)

app.include_router(chat.router)
app.include_router(quiz.router)
app.include_router(flashcards.router)
app.include_router(summary.router)
app.include_router(register.router)
app.include_router(login.router)
app.include_router(conversations.router)

@app.get("/")
def root():
    return {
        "message": "FastApi Endpoints",
        "status": "healthy"
    }

@app.get('/health')
def health():
    return {
        "status" : "ok",
        "message" : "API is running",
        "timestamp" : datetime.now(timezone.utc).isoformat(),
        "version" : "1.0.0"
    }  

@app.get('/db-test')
def db_test(db: Session = Depends(get_db)):
    return {"database": "connected"}

class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=5000)
    max_bullet: int = Field(default=5, ge=1, le=5)

@app.post("/summarize")
def chat(request: SummarizeRequest):
    words = request.text.split()

    return {
       "summary": [
           "This is a placeholder summary.",
           "The real summarization logic would be connected later.",
       ][:request.max_bullet],
       "word_count": len(words)
    }

class FlashcardRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=100)
    num_flashcards: int = Field(default=3, ge=1, le=20)

class Flashcard(BaseModel):
    front: str
    back: str

class FlashcardResponse(BaseModel):
    topic: str
    flashcards: list[Flashcard]

@app.post("/flashcards", response_model=FlashcardResponse)
def Flashcards(request: FlashcardRequest):
    clean_topic = request.topic.strip()
    if not clean_topic:
        raise HTTPException(
            status_code=400,
            detail="Topic cannot be empty or whitespace."
        )

    flashcards = []
    for index in range(1, request.num_flashcards + 1):
        flashcards.append({
            "front": f"Flashcard {index}: What is one key idea about{clean_topic}",
            "back": f"This card explains an important idea about {clean_topic}."
        })

    return FlashcardResponse(topic=clean_topic, flashcards=flashcards)
