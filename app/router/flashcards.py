from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.ai import llm_client
import json

router = APIRouter(prefix="/flashcards", tags=["flashcards"])


class FlashcardRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=100)
    num_flashcards: int = Field(default=3, ge=1, le=20)


class Flashcard(BaseModel):
    front: str
    back: str


class FlashcardResponse(BaseModel):
    topic: str
    flashcards: list[Flashcard]
    model: str
    token_used: int


@router.post("/flashcards", response_model=FlashcardResponse)
def flashcards(request: FlashcardRequest):

    clean_topic = request.topic.strip()

    if not clean_topic:
        raise HTTPException(
            status_code=400,
            detail="Topic cannot be empty or whitespace."
        )

    prompt = f"""
    Generate {request.num_flashcards} educational flashcards
    about {clean_topic}.

    Requirements:
    1. Each flashcard must have a front and a back.
    2. The front should contain a clear question or concept.
    3. The back should contain the correct answer or explanation.
    4. Keep the explanations simple and beginner-friendly.
    5. Avoid repeating questions.
    6. Generate exactly {request.num_flashcards} flashcards.

    Return ONLY valid JSON in this exact structure:

    {{
        "flashcards": [
            {{
                "front": "What is ...?",
                "back": "..."
            }}
        ]
    }}
    """

    result = llm_client(prompt)

    if not result or result.get("model") == "error":
        raise HTTPException(
            status_code=500,
            detail="Unable to generate flashcards."
        )

    try:
        flashcard_data = json.loads(result["answer"])

        return FlashcardResponse(
            topic=clean_topic,
            flashcards=flashcard_data["flashcards"],
            model=result["model"],
            token_used=result["token_used"]
        )

    except (ValueError, KeyError, TypeError) as e:
        raise HTTPException(
            status_code=500,
            detail=f"Invalid flashcard response from AI: {str(e)}"
        )
