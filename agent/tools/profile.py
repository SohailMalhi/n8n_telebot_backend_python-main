from zoneinfo import ZoneInfo
from langchain_core.tools import tool# or from langgraph.tools import tool
from pydantic import BaseModel, Field
from typing import Optional

from helpers.interface import IvanterConfig

class UpdateUserSettingsInput(BaseModel):
    timezone: Optional[str] = Field(None, description="User's preferred timezone in IANA format, e.g., 'Europe/Berlin'")
    location: Optional[str] = Field(None, description="User's location as a human-readable string, e.g., 'Berlin, Germany'")


from langchain_core.tools import tool
from sqlalchemy import update
from sqlalchemy.ext.asyncio import AsyncSession
from langchain_core.runnables import RunnableConfig


from agent.db import User  # your SQLAlchemy model

@tool(args_schema=UpdateUserSettingsInput)
async def update_user_settings(config: RunnableConfig, timezone: Optional[str] = None, location: Optional[str] = None, ) -> str:
    """
    Update the current user's timezone and/or location.
    """

    conf: IvanterConfig = config["configurable"]
    session = conf["db"]
    user = conf["user"]
    # dummy user ID — in real usage, fetch from context or session

    update_values = {}

    if timezone:
       try:
           ZoneInfo(timezone)
           update_values["timezone"] = timezone
       except:
           return f"Error: Timezone {timezone} isn't in valid IANA format"
       

    if location: update_values["location"] = location

    result = await session.execute(
        update(User)
            .where(User.id == user.id)
            .values(update_values)
    )
    await session.commit()

    return f"User settings updated: timezone={timezone}, location={location}"

