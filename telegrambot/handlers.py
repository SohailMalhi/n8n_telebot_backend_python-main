import json
from typing import List, TypedDict
from langchain_core.messages import BaseMessage
from telegram import Update
from telegram.ext import ContextTypes
import logging
from typing import cast
import requests

from pydantic import BaseModel

from helpers.config import TelegramBotConfig

logger = logging.getLogger(__name__)

# from agent.agent import agent
from agent.agent import app

agent = app
config = TelegramBotConfig()

class GraphInvokationResult(BaseModel):
    messages: List[BaseMessage]

class ToolCallFunctionDetails(TypedDict):
    name: str
    arguments: str

class ToolCallDetails(TypedDict):
    id: str
    function: ToolCallFunctionDetails


def generate_tool_reports(msgs: List[BaseMessage]) -> List[str]:
    tool_reports = []

    for i in range(len(msgs) - 2, -1, -1):
        print(f"Msg {i} (type {type(msgs[i])}): {msgs[i]}")
        
        if msgs[i].additional_kwargs.get("tool_calls"):
            for call in msgs[i].additional_kwargs["tool_calls"]:
                tool_call = cast(ToolCallDetails, call)
                args: dict = json.loads(tool_call["function"]["arguments"])
                args_report = ", ".join(f"{k} = {v}" for k, v in args.items())
                tool_report = f"⚙️ Tool invoked: {tool_call['function']['name']}"
                
                if args_report: tool_report += f" with {args_report}"
                
                tool_reports.append(tool_report)
                
        if msgs[i].type == "human":
            break

    # TODO: reverse array
    return list(reversed(tool_reports))




async def handle_message_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['last_request'] = update.message.text
    context.user_data['last_update'] = update

    chat_message = await update.message.reply_text(text='Working on it... ⏳')

    base_url = config.api_base_url
    api_endpoint = base_url + "/message"
    # Example: assuming `url` is defined before this
    if isinstance(api_endpoint, str) and api_endpoint.startswith("http"):
        try:
            res = requests.post(api_endpoint, json={"message": update.message.text, "thread_id": update.message.chat_id})
            res.raise_for_status()
        except requests.ConnectionError as e:
            print(f"Connection error: {e}")
        except requests.RequestException as e:
            print(f"Request failed: {e}")
    else:
        print(f"[ERROR] Invalid URL: {api_endpoint}")
        await update.message.reply_text("Bot configuration error: invalid URL.")
        return

    # res = requests.post(url=api_endpoint, json={"message": update.message.text, "thread_id": update.message.chat_id})
    # res = requests.post(...)

    print("Status code:", res.status_code)
    print("Response text:", repr(res.text))

    if res.ok and res.text.strip():
        try:
            json_data = res.json()
            validated = GraphInvokationResult.model_validate(json_data)
        except Exception as e:
            print("Failed to parse JSON:", e)
    else:
        print("Request failed or empty body.")
    msgs = validated.messages
    tool_reports = generate_tool_reports(msgs)

    for tool_report in tool_reports:
        await update.message.reply_text(text=tool_report)

    agent_response = msgs[-1].content

    await context.bot.delete_message(
        chat_id=update.message.chat_id, message_id=chat_message.message_id)
    await update.message.reply_text(
        text=f"[🤖] {agent_response}")


# TODO: fix this handler to use REST API communication


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    """Handle uncaught exceptions and notify the user."""
    # Log the full exception with traceback
    logger.error("Exception while handling an update:", exc_info=context.error)

    # Try to extract the first line of the error for user feedback
    error_summary = str(context.error).strip().split('\n')[0]

    # Send a message to the user if possible
    if isinstance(update, Update) and update.effective_message:
        await update.effective_message.reply_text(
            f"⚠️ An error occurred:\n`{error_summary}`\n\nPlease try again later.",
            parse_mode="Markdown"
        )

    # Optional: send full traceback to yourself (admin) if needed
    # admin_chat_id = YOUR_CHAT_ID
    # await context.bot.send_message(chat_id=admin_chat_id, text=tb_text)
