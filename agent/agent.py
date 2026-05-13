from datetime import datetime
from typing import List

import requests
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.messages import SystemMessage
from langchain_core.messages.utils import (trim_messages, count_tokens_approximately)
from langchain_core.runnables import RunnableConfig
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph
from langgraph.prebuilt import create_react_agent
from langgraph.prebuilt.chat_agent_executor import AgentState
from sqlalchemy.ext.asyncio import AsyncSession

from agent.db import User
from agent.tools.calendar import create_calendar_event, delete_calendar_event, get_calendar_event, \
    list_calendar_events, update_calendar_event
from agent.tools.clickup import create_clickup_task, get_clickup_lists , get_clickup_tasks , update_clickup_task , delete_clickup_task
from agent.tools.mymailer import archive_email, get_emails, list_email_folders, send_email_smtp
from agent.tools.profile import update_user_settings
from helpers.config import BaserowConfig
from helpers.internet_client import client

# Define logging hook
checkpointer = InMemorySaver()

from dotenv import load_dotenv
import os

load_dotenv()  # Loads from .env by default

# Now you can access them like this:
api_key = os.getenv("OPENAI_API_KEY")

model = ChatOpenAI(model="o4-mini", http_client=client)

from zoneinfo import ZoneInfo, available_timezones


def is_valid_timezone(tz_str: str) -> bool:
    return tz_str in available_timezones()


# This function will be called every time before the node that calls LLM
def trim_history_hook(state: AgentState):
    trimmed_messages = trim_messages(state["messages"], strategy="last",
        token_counter=count_tokens_approximately, max_tokens=7000, start_on="human",
        end_on=("human", "tool"), )
    return {"llm_input_messages": trimmed_messages}


def post_model_hook(state: AgentState) -> AgentState:
    """A simple post model hook to log the state after agent runs"""
    messages = state["messages"]

    for msg in messages:
        msg.pretty_print()

    return state


def get_baserow_memories() -> List:
    headers = {"Authorization": f"Token {config.api_key}"}

    base_url = "https://api.baserow.io"
    table_id = 567174
    path = f"/api/database/rows/table/{table_id}/"

    response = requests.get(url=base_url + path, headers=headers)
    return response.json()


def format_user_prompt(user: User) -> str:
    now = datetime.now()

    try:
        zone = ZoneInfo(user.timezone)
        now = datetime.now(tz=zone)
    except:
        pass

    memories = "\n".join([
        # f"(ID ={memory.get('id')}) {memory.get('field_4572337')}: {memory.get('field_4554401')}"
        # for memory in get_baserow_memories().get("results")[:75]
    ])

    return f"""You are a helpful AI personal assistant, your name is Laila. You have access to 
    certain tools, including vector memory retrieval, to execute tasks for the user. IMPORTANT: Never re-try 
    tools more than 2 times, this is strictly forbidden If it doesn't work, get back to user. Keep your tone humane and warm 
    and professional. Always address user by their name. Always show initiative and try to handle 
    as many things as you safely can without escalating and wasting user's time. If you don't 
    have access to a needed tool, tell it and don't lie that you've done something you haven't.

Today's date: {now}

Relevant information about the user:
Name: {user.name or 'N/A'}
Bio: {user.bio or 'N/A'}
Primary email: {user.primary_email or 'N/A'}
Primary phone number: {user.primary_phone_number or 'N/A'}
Location: {user.location or 'N/A'}
Timezone: {user.timezone or 'N/A'}
Preferred language: {user.preferred_language_code or 'N/A'}

Memories from user database:

{memories}
"""


def generate_system_prompt(state: AgentState, config: RunnableConfig):
    user: (User | None) = config["configurable"].get("user")

    if user != None:
        system_message_content = format_user_prompt(user)
        print("System message\n\n", system_message_content)
        new_system_message = SystemMessage(content=system_message_content)
        return [new_system_message] + state["messages"]

    return state["messages"]


graph = StateGraph(AgentState)


@tool(description="Test tool. Pass random input")
async def test_tool(a: int, config: RunnableConfig):
    db: AsyncSession = config["configurable"].get("db")

    print("session", db)

    print(f"Async Test tool called with a = {a}")
    return True


config = BaserowConfig()

agent = create_react_agent(
    model=model,
    tools=[
        get_clickup_lists,
        create_clickup_task,
        get_clickup_tasks , 
        update_clickup_task , 
        delete_clickup_task , 
        list_email_folders,
        get_emails,
        archive_email,
        send_email_smtp,
        # retrieve_fact,
        # test_tool,
        # TavilySearchResults(max_results=3),
        create_calendar_event,
        get_calendar_event,
        list_calendar_events,
        delete_calendar_event,
        update_calendar_event,
        update_user_settings
    ],
    pre_model_hook=trim_history_hook,
    prompt=generate_system_prompt
)

AGENT = "agent"
POST_MODEL_HOOK = "post_hook"

graph.add_node(AGENT, agent);
graph.add_node(POST_MODEL_HOOK, post_model_hook);

graph.set_entry_point(AGENT);
graph.add_edge(AGENT, POST_MODEL_HOOK);
graph.set_finish_point(POST_MODEL_HOOK);

app = graph.compile(checkpointer=checkpointer)
