from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from app.services.ai import llm_client
from typing import List
import json

router = APIRouter(prefix="/summary", tags=["summary"])


class SummarizeRequest(BaseModel):
    text: str = Field(..., min_length=20, max_length=5000)
    max_bullet: int = Field(default=5, ge=1, le=5)


class SummaryResponse(BaseModel):
    summary: List[str]
    word_count: int
    model: str
    token_used: int


@router.post("/summarize", response_model=SummaryResponse)
def summarize(request: SummarizeRequest):

    words = request.text.split()

    prompt = f"""
    Summarize the following text into {request.max_bullet} bullet points.

    Requirements:
    1. Keep the summary concise and easy to understand.
    2. Focus on the most important information.
    3. Use simple language.
    4. Return exactly {request.max_bullet} bullet points.
    5. Each bullet point should contain one key idea.

    Text to summarize:
    {request.text}

    Return ONLY valid JSON in this exact structure:

    {{
        "summary": [
            "First key point",
            "Second key point",
            "Third key point"
        ]
    }}
    """

    result = llm_client(prompt)

    if not result or result.get("model") == "error":
        raise HTTPException(
            status_code=500,
            detail="Unable to generate summary."
        )

    try:
        summary_data = json.loads(result["answer"])

        return SummaryResponse(
            summary=summary_data["summary"],
            word_count=len(words),
            model=result["model"],
            token_used=result["token_used"]
        )

    except (ValueError, KeyError, TypeError) as e:
        raise HTTPException(
            status_code=500,
            detail=f"Invalid summary response from AI: {str(e)}"
        )
