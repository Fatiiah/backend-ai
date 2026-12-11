# Async Upgrade Report

## 1. Overview

The purpose of this upgrade was to improve the responsiveness and efficiency of the AI Study Assistant backend by introducing asynchronous AI operations.

Previously, AI generation requests were handled sequentially. This meant that the application had to wait for one operation to finish before starting another.

The upgrade introduces asynchronous processing using Python's `async` and `await`, together with `asyncio.gather()` to execute multiple AI operations concurrently.

## 2. Updated Endpoint

A new endpoint was introduced:

**Endpoint:** `POST /study-pack/generate`

This endpoint generates three study resources for a given topic:

- A study summary.
- Multiple-choice quiz questions.
- Study flashcards.

### Sample request

```json
{
    "topic": "Introduction to Biotechnology",
    "number_of_questions": 5,
    "number_of_cards": 5
}
```

### Expected response

The endpoint returns a JSON response containing:

- `summary`
- `quiz`
- `flashcards`

The endpoint uses Pydantic models to validate incoming requests and structure the response.

## 3. Async Flow

The asynchronous implementation involves the following steps:

1. The client sends a POST request to `/study-pack/generate`.
2. FastAPI receives the request through the asynchronous `generate_study_pack()` endpoint.
3. The endpoint calls three asynchronous service functions:
   - `generate_summary_async()`
   - `generate_quiz_async()`
   - `generate_flashcards_async()`
4. Each service function prepares a prompt and calls `generate_ai_content_async()`.
5. The shared AI service communicates with Gemini using its asynchronous client:

   `client.aio.models.generate_content()`

6. The endpoint uses `asyncio.gather()` to execute the three AI generation tasks concurrently.
7. Once all three operations finish, their results are returned in a single response.

### Error and timeout handling

The endpoint uses `asyncio.wait_for()` to prevent individual AI operations from waiting indefinitely.

It also handles:
- **504 Gateway Timeout:** When an AI operation takes longer than the allowed time.
- **503 Service Unavailable:** When the AI service is temporarily unavailable.
- **500 Internal Server Error:** When an unexpected error occurs.

## 4. Timeout Test

To test timeout handling, I temporarily reduced the timeout value in `study_pack.py` from 40 seconds to 0.001 seconds.

Example:

```python
summary, quiz, flashcards = await asyncio.gather(
    asyncio.wait_for(
        generate_summary_async(request.topic),
        timeout=0.001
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
```

### Expected test result

The summary operation is expected to time out, causing the endpoint to return:

**HTTP Status Code:** `504 Gateway Timeout`

**Response:**

```json
{
    "detail": "The AI service took too long. Please try again."
}
```

After completing the test, the timeout value should be restored to 40 seconds.

## 5. When Does Async Help?

Asynchronous programming is particularly useful when an application performs I/O-bound operations, such as:

- Calling external AI APIs.
- Fetching information from databases.
- Making HTTP requests to third-party services.
- Reading or writing files.

For example, generating a summary, quiz, and flashcards requires three separate requests to the Gemini API.

With sequential execution, each operation must finish before the next begins.

With asynchronous execution using `asyncio.gather()`, the application can wait for all three operations concurrently instead of waiting for each one individually.

This can significantly reduce the total response time when the operations spend most of their time waiting for external services.

However, asynchronous programming does not automatically make CPU-intensive tasks faster.

## 6. Conclusion

The AI Study Assistant backend was upgraded to support asynchronous AI generation.

The implementation uses:
- Python `async` and `await`.
- Gemini's asynchronous API client.
- `asyncio.gather()` for concurrent execution.
- `asyncio.wait_for()` for timeout handling.
- FastAPI HTTP exceptions for error responses.

This makes the backend more efficient when handling multiple independent AI API requests and provides better control over slow or unavailable external services.