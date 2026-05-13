import io

import openai
import requests
from telegram import Update, File
from telegram.ext import ContextTypes

from telegrambot.handlers import config, GraphInvokationResult

MAX_IMAGE_SIZE_PX = 1024  # Adjustable limit


async def download_reasonable_photo(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> bytearray:
    photo_sizes = update.message.photo

    # Step 1: Choose best photo ≤ 1024 px
    reasonable_photos = [p for p in photo_sizes if max(p.width, p.height) <= MAX_IMAGE_SIZE_PX]
    selected = reasonable_photos[-1] if reasonable_photos else photo_sizes[
        -1]  # fallback to largest

    print([f"{photo.width} x {photo.height}" for photo in photo_sizes])
    print(selected.height, selected.width)

    # Step 2: Download
    file: File = await selected.get_file()
    byte_data: bytearray = await file.download_as_bytearray()

    return byte_data


async def handle_message_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    client = openai.OpenAI()
    photo = update.message.photo[-1]  # highest resolution
    byte_data = await download_reasonable_photo(update, context)
    file_like = io.BytesIO(byte_data)  # <- your bytearray
    file_like.name = "image.jpg"  # required

    result = client.files.create(file=file_like, purpose="vision", )

    file_id = result.id

    print("Uploaded file id: ", file_id)

    system_message = {"role": "developer",
        "content": "You are a pre-processor element for a LangGraph agent. Your goal is to "
                   "describe the image that will be sent to you in maximum detail, so that the "
                   "actual agent can understand context and best respond to user's query."}

    message = {"role": "user",
        "content": [{"type": "input_text", "text": update.message.caption or ""},
            {"type": "input_image", "file_id": file_id, }, ], }

    image_summary = client.responses.create(input=[system_message, message], model="gpt-4.1")

    result = image_summary.output_text

    message_to_agent = (f"<system>User has sent an image, which has been analyzed by gpt-4.1: "
                        f"{image_summary.output_text}\
                        n\n</system>\n<user>{update.message.caption}</user>")

    print("Photo summary: ", result)

    base_url = config.api_base_url
    api_endpoint = base_url + "/message"
    res = requests.post(url=api_endpoint,
                        json={"message": message_to_agent, "thread_id": update.message.chat_id})

    validated = GraphInvokationResult.model_validate(res.json())

    await update.message.reply_text(validated.messages[-1].content)
