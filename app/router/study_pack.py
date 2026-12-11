import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.ai_services import (
    generate_summary_async,
    generate_quiz_async,
    generate_flashcards_async
)

router = APIRouter(
    prefix="/study-pack",
    tags=["Study Pack"]
)


class StudyPackRequest(BaseModel):
    topic: str = Field(min_length=1)
    number_of_questions: int = Field(default=10, ge=1, le=30)
    number_of_cards: int = Field(default=10, ge=1, le=30)


class StudyPackResponse(BaseModel):
    summary: str
    quiz: str
    flashcards: str


@router.post("/generate", response_model=StudyPackResponse)
async def generate_study_pack(request: StudyPackRequest):

    try:
        summary, quiz, flashcards = await asyncio.gather(

            asyncio.wait_for(
                generate_summary_async(request.topic),
                timeout=40
            ),

            asyncio.wait_for(
                generate_quiz_async(
                    request.topic,
                    request.number_of_questions
                ),
                timeout=40
            ),

            asyncio.wait_for(
                generate_flashcards_async(
                    request.topic,
                    request.number_of_cards
                ),
                timeout=40
            )

        )

        return StudyPackResponse(
            summary=summary,
            quiz=quiz,
            flashcards=flashcards
        )

    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="The AI service took too long. Please try again."
        )

    except Exception as exc:
        status = getattr(exc, "code", None)

        if status is None:
            status = getattr(exc, "status_code", None)

        if status in (429, 500, 502, 503, 504):
            raise HTTPException(
                status_code=503,
                detail="The AI service is temporarily unavailable. Please try again."
            )

        raise HTTPException(
            status_code=500,
            detail="An unexpected error occurred while generating your study pack."
        )
