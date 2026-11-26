# AI Learning API

An AI-powered REST API built with **FastAPI** and Python. It uses Large Language Models (LLMs) to provide learning tools such as AI chat, quiz generation, text summarization, and flashcard generation.

## Features

- AI Chat – Interact with an AI assistant.
- Quiz Generator – Generate multiple-choice questions on any topic.
- Text Summarizer – Summarize long texts into concise bullet points.
- Flashcard Generator – Generate educational flashcards with questions and answers.
- Health Check – Monitor API status and availability.

## Tech Stack

- Python
- FastAPI
- Pydantic
- Uvicorn
- Large Language Models (LLMs)

## Project Structure

    app/
    ├── main.py
    ├── router/
    │   ├── chat.py
    │   ├── quiz.py
    │   ├── summarize.py
    │   └── flashcards.py
    └── services/
        └── ai.py

## Installation

1. Clone the repository:

   ```bash
   git clone <your-repository-url>
   cd <project-folder>