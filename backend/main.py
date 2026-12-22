from pathlib import Path

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from .summarizer import summarize_large_text

PROJECT_ROOT = Path(__file__).resolve().parent.parent
templates = Jinja2Templates(directory=PROJECT_ROOT / "templates")
app = FastAPI()


def render_summarizer(
    request: Request,
    *,
    text: str = "",
    summary: str | None = None,
    error: str | None = None,
    status_code: int = 200,
):
    return templates.TemplateResponse(
        request=request,
        name="summarizer.html",
        context={
            "text": text,
            "summary": summary,
            "error": error,
            "original_word_count": len(text.split()),
            "summary_word_count": len(summary.split()) if summary else 0,
        },
        status_code=status_code,
    )


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return render_summarizer(request)


@app.post("/summarize", response_class=HTMLResponse)
def summarize(request: Request, text: str = Form(...)):
    if not text.strip():
        return render_summarizer(
            request,
            text=text,
            error="Enter some text to summarize.",
            status_code=400,
        )

    summary = summarize_large_text(text)
    return render_summarizer(request, text=text, summary=summary)
