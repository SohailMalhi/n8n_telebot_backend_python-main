import openai
import requests
from moviepy.audio.io.AudioFileClip import AudioFileClip
from telegram import Update
from telegram.ext import ContextTypes

from telegrambot.handlers import config, GraphInvokationResult, generate_tool_reports


async def handle_message_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    voice_received_message = await update.message.reply_text(
        "I've received a voice message! Please give me a second to respond ⏳")
    voice_file = await context.bot.getFile(update.message.voice.file_id)
    await voice_file.download_to_drive("voice_message.ogg")
    audio_clip = AudioFileClip("voice_message.ogg")
    audio_clip.write_audiofile("voice_message.mp3")
    audio_file = open("voice_message.mp3", "rb")

    with open("voice_message.mp3", "rb") as audio_file:
        transcript = openai.audio.transcriptions.create(
            model="whisper-1",
            file=audio_file
        ).text

        await context.bot.delete_message(
            chat_id=update.message.chat_id,
            message_id=voice_received_message.message_id)
        await update.message.reply_text(
            text=f"[🙎‍♂️]: _{transcript}_", parse_mode="Markdown")

        base_url = config.api_base_url
        api_endpoint = base_url + "/message"
        res = requests.post(url=api_endpoint, json={"message": transcript, "thread_id": update.message.chat_id})

        validated = GraphInvokationResult.model_validate(res.json())
        msgs = validated.messages
        tool_reports = generate_tool_reports(msgs)

        for tool_report in tool_reports:
            await update.message.reply_text(text=tool_report)

        agent_response = msgs[-1].content

        await update.message.reply_text(
            text=f"[🤖] {agent_response}")
