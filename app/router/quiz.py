from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.ai import llm_client
from typing import List
import json
router = APIRouter(prefix="/quiz", tags=["quiz"])

class QuizRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=100)
    num_questions: int = Field(default=3, ge=1, le=3)

class Question(BaseModel):
    question: str
    options: List[str]
    answer: str

class QuizResponse(BaseModel):
    questions: List[Question]
    model: str
    token_used: int

@router.post('/quiz')
def quiz(request: QuizRequest):
    prompt = f""" 
    Generate {request.num_questions} multiple choice quiz questions
    about {request.topic}.
    Requirements:
    1. Each question must have exactly four options.
    2. Each question must have only one correct answer.
    3. Questions should be suitable for beginners.
    4. Return the correct answer as one of the four options.
    Return ONLY valid JSON in this exact structure:

    {{
        "questions": [
            {{
                "question": "Question goes here",
                "options": [
                    "Option A",
                    "Option B",
                    "Option C",
                    "Option D",
                ],
                "answer": "Correct option"
            }}
        ]
    }}
"""
    result = llm_client(prompt)

    if not result or result.get("model") == "error":
        raise HTTPException(
            status_code = 500,
            detail = "Unable to generate quiz questions."
        )

    try:
        quiz_data = json.loads(result["answer"])

        return QuizResponse(
            questions=quiz_data["questions"],
            model=result["model"],
            token_used=result["token_used"]
        )

    except (ValueError, KeyError, TypeError) as e:
        raise HTTPException(
            status_code=500,
            detail=f"Invalid quiz response from AI: {str(e)}"
        )

