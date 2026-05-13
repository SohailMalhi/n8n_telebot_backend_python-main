# database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base
import os
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

# Create async engine
engine = create_async_engine(DATABASE_URL, echo=False, pool_pre_ping=True)

# Create session factory
AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Base class for models
Base = declarative_base()

# Dependency to get a DB session
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session

# models.py
from sqlalchemy import BigInteger, Column, Integer, String, Boolean, Text


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    is_owner = Column(Boolean, default=False)
    preferred_language_code = Column(String, default="en")

    # New columns
    location = Column(String, nullable=True)  # e.g. "Madrid, Spain"
    timezone = Column(String, nullable=True)  # e.g. "Europe/Madrid"
    primary_email = Column(String, nullable=True)
    primary_phone_number = Column(String, nullable=True)
    bio = Column(Text, nullable=True)
    telegram_chat_id = Column(BigInteger, unique=True, nullable=True)
