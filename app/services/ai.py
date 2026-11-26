from google import genai
from google.genai import errors, types
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is not set in the environment variables.")

SYSTEM_PROMPT = """
    You are a helpful assistant that provides concise and accurate answers to user queries. 
    Explain concepts clearly and use examples when useful. If the question is ambiguos, ask for clarification.
"""


def llm_client(user_message: str):
    try:
        client = genai.Client(api_key=api_key)
        interation = client.interactions.create(
            model="gemini-3.5-flash-lite",
            input=user_message,
            system_instruction=SYSTEM_PROMPT
        )
        return {
            "answer": interation.output_text,
            "model": "gemini-3.5-flash-lite",
            "token_used" : 0,
        }

    except errors.ClientError as e :
        if e.code in (400, 401, 403):
            return {
                "answer": "Invalid API key. Please check the backend configuration.",
                "model": "error",
                "tokens_user": 0,
            }
        raise
    