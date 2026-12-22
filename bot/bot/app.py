"""Telegram handlers for chat, audio delivery, and a separate call worker."""
from __future__ import annotations

import logging
from typing import Any

import httpx
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from .config import Settings, is_admin, valid_audio_url

logger = logging.getLogger(__name__)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "Hi! I can answer questions with /ask, send audio with /play, or ask the separate call worker to play audio with /voiceplay. Use /help for details."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(
        "/ask <text> — ask the configured OpenAI-compatible API\n"
        "/play <Telegram file_id|https://audio-url> — send audio with Telegram's native player; reply to an audio message with /play to resend it\n"
        "/voiceplay <https://audio-url> — request playback in a group voice chat through the separate worker\n"
        "/leave — ask the worker to leave the current chat's call\n\n"
        "Sending audio to the chat is not voice-chat streaming. This bot never joins calls itself; voice-chat playback requires a separate worker with an MTProto user session."
    )


async def ask(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    settings: Settings = context.application.bot_data["settings"]
    if not is_admin(settings, update.effective_user.id if update.effective_user else None):
        await update.effective_message.reply_text("You are not authorized to use this bot.")
        return
    question = " ".join(context.args).strip()
    if not question:
        await update.effective_message.reply_text("Usage: /ask <text>")
        return
    if not settings.openai_api_key:
        await update.effective_message.reply_text("Chat is not configured: OPENAI_API_KEY is missing.")
        return
    url = settings.openai_base_url + "/chat/completions"
    try:
        async with httpx.AsyncClient(timeout=45.0) as client:
            response = await client.post(
                url,
                headers={"Authorization": f"Bearer {settings.openai_api_key}"},
                json={"model": settings.openai_model, "messages": [{"role": "user", "content": question}]},
            )
            response.raise_for_status()
            payload = response.json()
            answer = payload["choices"][0]["message"]["content"]
            if isinstance(answer, list):
                answer = "\n".join(str(part.get("text", "")) for part in answer if isinstance(part, dict))
            answer = str(answer).strip()
            if not answer:
                raise ValueError("empty completion")
    except (httpx.HTTPError, KeyError, IndexError, ValueError, TypeError):
        logger.warning("Chat API request failed")
        await update.effective_message.reply_text("Sorry, the chat service is temporarily unavailable.")
        return
    # Telegram text messages are limited to 4096 characters.
    for offset in range(0, len(answer), 4000):
        await update.effective_message.reply_text(answer[offset:offset + 4000])


async def play(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    message = update.effective_message
    args = context.args
    audio = message.reply_to_message.audio if message.reply_to_message else None
    voice = message.reply_to_message.voice if message.reply_to_message else None
    target: str | None = args[0] if args else (audio.file_id if audio else voice.file_id if voice else None)
    if not target:
        await message.reply_text("Usage: /play <file_id|https://audio-url>, or reply to an audio/voice message with /play.")
        return
    if target.startswith("http") and not valid_audio_url(target):
        await message.reply_text("Audio URLs must use HTTPS.")
        return
    settings: Settings = context.application.bot_data["settings"]
    if not is_admin(settings, update.effective_user.id if update.effective_user else None):
        await message.reply_text("You are not authorized to use this bot.")
        return
    try:
        await message.reply_audio(audio=target)
    except Exception:
        logger.warning("Telegram audio send failed")
        await message.reply_text("Could not send that audio. Check the URL or Telegram file ID.")


async def worker_request(update: Update, context: ContextTypes.DEFAULT_TYPE, action: str, audio_url: str | None = None) -> None:
    message = update.effective_message
    settings: Settings = context.application.bot_data["settings"]
    if not is_admin(settings, update.effective_user.id if update.effective_user else None):
        await message.reply_text("You are not authorized to use this bot.")
        return
    if not settings.worker_base_url or not settings.worker_api_token:
        await message.reply_text("Voice-chat worker is not configured.")
        return
    if action == "play" and (not audio_url or not valid_audio_url(audio_url)):
        await message.reply_text("Usage: /voiceplay <https://audio-url>")
        return
    chat_id = update.effective_chat.id
    route = f"/{action}"
    payload: dict[str, Any] = {"chat_id": chat_id}
    if audio_url:
        payload["url"] = audio_url
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                f"{settings.worker_base_url}{route}",
                headers={"Authorization": f"Bearer {settings.worker_api_token}"},
                json=payload or None,
            )
            response.raise_for_status()
    except httpx.HTTPError:
        logger.warning("Call worker request failed: action=%s", action)
        await message.reply_text("The voice-chat worker could not complete that request.")
        return
    await message.reply_text({"play": "Playback requested in the voice chat.", "leave": "Worker leave requested."}[action])


async def voiceplay(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    url = context.args[0] if context.args else None
    await worker_request(update, context, "play", url)


async def leave(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await worker_request(update, context, "leave")


def create_application(settings: Settings) -> Application:
    application = Application.builder().token(settings.telegram_token).build()
    application.bot_data["settings"] = settings
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("ask", ask))
    application.add_handler(CommandHandler("play", play))
    application.add_handler(CommandHandler("voiceplay", voiceplay))
    application.add_handler(CommandHandler("leave", leave))
    return application


def main() -> None:
    import os

    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(name)s %(message)s")
    settings = Settings.from_env()
    create_application(settings).run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
