from google import genai
from google.genai import errors, types
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set in the environment variables.")

SYSTEM_PROMPT = """
You are a helpful assistant that provides concise and accurate answers
to user queries. Explain concepts clearly and use examples when useful.
If the question is ambiguous, ask for clarification.
"""

ROLE_MAP = {
    "user": "user",
    "assistant": "assistant",
    "model": "model",
}

MODEL_NAME = "gemini-3.5-flash-lite"


def _build_contents(
    user_message: str,
    history: list[dict] | None
) -> list[types.Content]:

    contents: list[types.Content] = []

    if history:
        for msg in history:
            role = ROLE_MAP.get(msg.get("role", ""), "user")
            text = msg.get("content", "")

            contents.append(
                types.Content(
                    role=role,
                    parts=[types.Part.from_text(text=text)],
                )
            )

    contents.append(
        types.Content(
            role="user",
            parts=[types.Part.from_text(text=user_message)],
        )
    )

    return contents


# EXISTING SYNCHRONOUS FUNCTIONS

def _run_generation(
    user_message: str,
    history: list[dict] | None
) -> dict:

    try:
        client = genai.Client(api_key=api_key)

        contents = _build_contents(user_message, history)

        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            ),
        )

        tokens_used = (
            response.usage_metadata.total_token_count
            if response.usage_metadata
            and response.usage_metadata.total_token_count
            else 0
        )

        return {
            "answer": response.text or "",
            "model": MODEL_NAME,
            "tokens_used": tokens_used,
        }

    except errors.ClientError as e:
        if e.code in (400, 401, 403):
            return {
                "answer": "Invalid API key. Please check the backend configuration",
                "model": "error",
                "tokens_used": 0,
            }
        raise


def llm_client(
    user_message: str,
    history: list[dict] | None = None
) -> dict:

    return _run_generation(user_message, history)


def generate_conversation_title(first_message: str) -> str:

    try:
        client = genai.Client(api_key=api_key)

        prompt = (
            "Generate a 3-5 word title for a conversation "
            f"based on the following message: '{first_message}'"
        )

        interaction = client.interactions.create(
            model=MODEL_NAME,
            input=prompt,
            system_instruction=(
                "You are a helpful assistant that generates "
                "concise conversation titles based on user messages."
            )
        )

        return interaction.output_text.strip()

    except errors.ClientError as e:
        if e.code in (400, 401, 403):
            return "Invalid API key. Please check the backend configuration."
        raise


# NEW ASYNCHRONOUS FUNCTIONS

async def generate_ai_content_async(prompt: str) -> str:
    """
    Generate AI content asynchronously using Gemini.
    """

    try:
        client = genai.Client(api_key=api_key)

        response = await client.aio.models.generate_content(
            model=MODEL_NAME,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
            ),
        )

        if not response.text:
            raise ValueError("The AI service returned an empty response.")

        return response.text

    except errors.ClientError as e:
        print(f"Gemini API error: {e}")
        raise

    except Exception as e:
        print(f"Unexpected AI service error: {e}")
        raise


async def generate_summary_async(topic: str) -> str:

    prompt = f"""
    Create a clear and comprehensive study summary
    about the following topic:

    {topic}

    Organize the summary using headings and bullet points.
    """

    return await generate_ai_content_async(prompt)


async def generate_quiz_async(
    topic: str,
    number_of_questions: int = 10
) -> str:

    prompt = f"""
    Generate {number_of_questions} multiple-choice questions
    about the following topic:

    {topic}

    Include four options (A-D), the correct answer
    and a brief explanation for each question.
    """

    return await generate_ai_content_async(prompt)


async def generate_flashcards_async(
    topic: str,
    number_of_cards: int = 10
) -> str:

    prompt = f"""
    Generate {number_of_cards} study flashcards
    about the following topic:

    {topic}

    Format each flashcard with a question and its answer.
    """

    return await generate_ai_content_async(prompt)
