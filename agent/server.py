# main.py
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from typing import List

from sqlalchemy import select

from agent.agent import app as graph
from langchain_core.messages import BaseMessage
from telegrambot.handlers import GraphInvokationResult

# from agent.db import User, engine, Base, get_db
from sqlalchemy.ext.asyncio import AsyncSession

app = FastAPI()

# Auto-create tables (optional; only do in dev)
# @app.on_event("startup")
# async def startup():
#     async with engine.begin() as conn:
#         await conn.run_sync(Base.metadata.create_all)
#         print("DB connection opened")

# @app.on_event("shutdown")
# async def shutdown():
#     await engine.dispose()  # ✅ closes connections, releases resources
#     print("connection closed.")

@app.get("/")
def hello_world():
    return "hello"

class MessageInput(BaseModel):
    message: str | dict | List[dict]
    thread_id: int

@app.post("/message")
async def message_assistant(
    body: MessageInput,
    # db: AsyncSession = Depends(get_db)  # You now have access to DB
) -> GraphInvokationResult:
    # Example use: await db.execute(...) or pass db to some service
    # result = await db.execute(select(User).where(User.telegram_chat_id == body.thread_id))
    # user = result.scalar_one_or_none()
    
    # response: GraphInvokationResult = await graph.ainvoke(
    #     input={"messages": body.message},
    #     config={"configurable": {"thread_id": body.thread_id, "db": db, "user": user}}
    # )
    response: GraphInvokationResult = await graph.ainvoke(
        input={"messages": body.message},
        config={"configurable": {"thread_id": body.thread_id}}
    )
    return response
