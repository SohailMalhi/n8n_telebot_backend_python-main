from typing import TypedDict
from langchain_core.tools import tool
from pydantic import BaseModel
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_core.runnables import RunnableConfig

from agent.db import User

class IvanterConfig(TypedDict):
    thread_id: str | int
    user: User
    db: AsyncSession