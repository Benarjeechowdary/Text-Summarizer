from sqlalchemy.orm import mapped_column,relationship,Mapped
from sqlalchemy import String,Integer,ForeignKey
from .database import Base

class User(Base):
    __tablename__='user'

    id:Mapped[int]=mapped_column(Integer,primary_key=True,index=True)
    username:Mapped[str]=mapped_column(String(50),nullable=False,unique=True)
    email:Mapped[str]=mapped_column(String(100),nullable=False,unique=True)
    password:Mapped[str]=mapped_column(String(100),nullable=False)