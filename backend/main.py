import os
import secrets
from pathlib import Path
from typing import Annotated, Optional

from fastapi import Depends, FastAPI, Form, Request, status
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from sqlalchemy.orm import Session
from starlette.middleware.sessions import SessionMiddleware

from . import models
from .database import Base, engine, get_db
from .hashing import Hashing
from .summarizer import summarize_large_text

app = FastAPI()
PROJECT_ROOT = Path(__file__).resolve().parent.parent

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SESSION_SECRET", secrets.token_hex(32)),
)

app.mount("/static", StaticFiles(directory=PROJECT_ROOT / "static"), name="static")
templates = Jinja2Templates(directory=PROJECT_ROOT / "templates")
Base.metadata.create_all(bind=engine)


def get_current_user(request: Request) -> Optional[dict]:
    user_id = request.session.get("user_id")
    if not user_id:
        return None
    return {
        "id": user_id,
        "username": request.session.get("username"),
        "email": request.session.get("email"),
    }


def render_template(request: Request, name: str, **context):
    user = get_current_user(request)
    return templates.TemplateResponse(
        request=request,
        name=name,
        context={
            "user": user,
            "error": request.query_params.get("error"),
            "success": request.query_params.get("success"),
            **context,
        },
    )


@app.get("/")
def index(request: Request):
    return render_template(request, "index.html")


@app.get("/login")
def login_page(request: Request):
    if get_current_user(request):
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return render_template(request, "login.html")


@app.get("/loginpage")
def login_page_legacy(request: Request):
    return RedirectResponse(url="/login", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/login")
def login_user(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Annotated[Session, Depends(get_db)] = None,
):
    email_check = db.execute(select(models.User).where(models.User.email == email))
    db_user = email_check.scalars().first()

    if not db_user or not Hashing.verify_password(password, db_user.password):
        return RedirectResponse(
            url="/login?error=Invalid+email+or+password",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    request.session["user_id"] = db_user.id
    request.session["username"] = db_user.username
    request.session["email"] = db_user.email

    return RedirectResponse(
        url="/dashboard?success=Welcome+back%2C+" + db_user.username.replace(" ", "+") + "!",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@app.get("/register")
def register_page(request: Request):
    if get_current_user(request):
        return RedirectResponse(url="/dashboard", status_code=status.HTTP_303_SEE_OTHER)
    return render_template(request, "register.html")


@app.get("/signuppage")
def register_page_legacy(request: Request):
    return RedirectResponse(url="/register", status_code=status.HTTP_303_SEE_OTHER)


@app.post("/signup")
def signup(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Annotated[Session, Depends(get_db)] = None,
):
    if password != confirm_password:
        return RedirectResponse(
            url="/register?error=Passwords+do+not+match",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    user_find = db.execute(select(models.User).where(models.User.username == username))
    if user_find.scalars().first():
        return RedirectResponse(
            url="/register?error=Username+already+taken",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    email_find = db.execute(select(models.User).where(models.User.email == email))
    if email_find.scalars().first():
        return RedirectResponse(
            url="/register?error=Email+already+registered",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    hashed_password = Hashing.hash_password(password)
    new_user = models.User(
        username=username,
        email=email,
        password=hashed_password,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    request.session["user_id"] = new_user.id
    request.session["username"] = new_user.username
    request.session["email"] = new_user.email

    return RedirectResponse(
        url="/dashboard?success=Account+created+successfully!",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@app.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(
        url="/?success=You+have+been+signed+out",
        status_code=status.HTTP_303_SEE_OTHER,
    )


@app.get("/dashboard")
def dashboard(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(
            url="/login?error=Please+sign+in+to+continue",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    return render_template(request, "dashboard.html", active_page="dashboard", user=user)


@app.get("/summarizer")
def summarizer_page(request: Request):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(
            url="/login?error=Please+sign+in+to+continue",
            status_code=status.HTTP_303_SEE_OTHER,
        )
    return render_template(request, "summarizer.html", active_page="summarizer", user=user)


@app.post("/summarize")
def summarize(
    request: Request,
    text: str = Form(...),
    db: Annotated[Session, Depends(get_db)] = None,
):
    user = get_current_user(request)
    if not user:
        return RedirectResponse(
            url="/login?error=Please+sign+in+to+continue",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    result = summarize_large_text(text)

    # Calculate word counts
    original_word_count = len(text.split())
    summary_word_count = len(result.split()) if result else 0

    return render_template(
        request,
        "summarizer.html",
        active_page="summarizer",
        user=user,
        summary=result,
        text=text,
        original_word_count=original_word_count,
        summary_word_count=summary_word_count,
    )
