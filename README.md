# Text Summarizer

Minimal FastAPI app for summarizing text with Groq.

## Run locally

1. Set `GROQ_API_KEY` in `.env`.
2. Install dependencies: `pip install -r requirements.txt`
3. Start the app: `uvicorn backend.main:app --reload`
4. Open `http://localhost:8000`.

The root page serves the summarizer. Submitting the form calls the backend
summarization function and renders the result on the same page.