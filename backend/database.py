from pathlib import Path

from sqlalchemy.engine import URL
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine

db_path = Path(__file__).resolve().parent.parent / "summarizer.db"
db_url = URL.create("sqlite", database=str(db_path))

engine=create_engine(db_url,connect_args={'check_same_thread':False},)
SessionLocal=sessionmaker(bind=engine,autoflush=False,autocommit=False)

Base=declarative_base()

def get_db():
    db=SessionLocal()
    try:
        yield db
    finally:
        db.close()
