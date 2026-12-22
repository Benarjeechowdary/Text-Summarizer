# AI Text Summarizer

A focused, full-stack text summarization web application built with FastAPI, Jinja2, LangChain, and Groq. Paste an article, report, or document into the browser, and the application generates a concise, neutral summary while preserving important names, organizations, dates, and numbers.

## Features

- Server-rendered web interface with an accessible, responsive layout
- Groq-powered summarization using the `openai/gpt-oss-120b` model
- Direct summarization for short text
- Map-reduce summarization for larger documents
- 3-5 sentence output for concise, factual summaries
- Character counter and live summarization state
- Input validation with clear user feedback
- Original and summary word counts
- Docker support and Vercel deployment configuration

## How It Works

The application uses LangChain prompt chains and routes text through two summarization strategies:

1. **Short text:** Text below 1,000 characters is sent directly to the map chain.
2. **Large text:** Text is split into overlapping chunks of 1,500 characters with a 200-character overlap. Each chunk is summarized independently, and the chunk summaries are combined and processed by the reduce chain.

Both prompt chains instruct the model to produce accurate, neutral summaries without adding facts or assumptions.

## Tech Stack

| Area | Technology |
| --- | --- |
| Web framework | FastAPI |
| Templates | Jinja2 |
| AI orchestration | LangChain Core |
| Language model | Groq via `langchain-groq` |
| Text splitting | `langchain-text-splitters` |
| Environment configuration | python-dotenv |
| ASGI server | Uvicorn |
| Frontend | HTML, CSS, JavaScript |
| Containerization | Docker |
| Hosting configuration | Vercel |

## Project Structure

```text
Text Summariser/
├── backend/
│   ├── __init__.py
│   ├── main.py          # FastAPI application, routes, and form handling
│   └── summarizer.py    # LangChain prompts and map-reduce summarization
├── templates/
│   └── summarizer.html  # Web interface and client-side interactions
├── main.py              # Root ASGI entry point
├── requirements.txt     # Python dependencies
├── dockerfile           # Docker runtime configuration
├── vercel.json          # Vercel function and template settings
└── README.md
```

## Prerequisites

- Python 3.12 or later
- A Groq API key
- Docker, if using container-based deployment

## Environment Configuration

Create a `.env` file in the project root:

```dotenv
GROQ_API_KEY=your_groq_api_key
```

The application loads environment variables automatically through `python-dotenv`. The Groq API key must be available when the application starts.

## Run Locally

1. Clone the repository and enter the project directory:

   ```bash
   git clone https://github.com/Benarjeechowdary/Text-Summarizer.git
   cd Text-Summarizer
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   Windows:

   ```powershell
   .venv\Scripts\Activate.ps1
   ```

   macOS/Linux:

   ```bash
   source .venv/bin/activate
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the development server:

   ```bash
   uvicorn backend.main:app --reload
   ```

5. Open the application:

   ```text
   http://localhost:8000
   ```

FastAPI also provides interactive API documentation at `/docs`.

## Application Routes

| Method | Route | Description |
| --- | --- | --- |
| `GET` | `/` | Renders the text summarization interface |
| `POST` | `/summarize` | Accepts form field `text` and renders the generated summary |
| `GET` | `/docs` | Opens FastAPI's interactive Swagger documentation |

## Run with Docker

Build the image from the project root:

```bash
docker build -t ai-text-summarizer .
```

Run the container and provide the Groq API key:

```bash
docker run --rm -p 8000:8000 --env GROQ_API_KEY=your_groq_api_key ai-text-summarizer
```

Alternatively, use an environment file:

```bash
docker run --rm -p 8000:8000 --env-file .env ai-text-summarizer
```

Then open `http://localhost:8000`.

## Deploy to Vercel

The repository includes a root `main.py` entry point for Vercel and a `vercel.json` configuration that includes the Jinja templates in the function bundle.

1. Import the repository into Vercel.
2. Keep the project root set to the repository root.
3. Add `GROQ_API_KEY` to the Vercel project environment variables.
4. Deploy or redeploy the project.

## Summarization Behavior

- Empty or whitespace-only submissions return HTTP `400` with a validation message.
- Text shorter than 1,000 characters uses a single model invocation.
- Larger text is divided into chunks of up to 1,500 characters.
- Adjacent chunks overlap by 200 characters to preserve context.
- The chunk summaries are reduced into a final 3-5 sentence summary.

Processing time varies with document size and Groq API availability.

## Troubleshooting

### Missing API key

Confirm that `GROQ_API_KEY` is defined in `.env` or in the runtime environment:

```bash
echo $GROQ_API_KEY
```

On Windows PowerShell:

```powershell
echo $env:GROQ_API_KEY
```

### Template not found

Run the application from the repository root so the template directory can be resolved relative to the project structure.

### Dependency or model errors

Reinstall dependencies and verify that your Groq account can access the configured model:

```bash
pip install --upgrade -r requirements.txt
```
