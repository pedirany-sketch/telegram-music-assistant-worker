# Telegram Music Assistant Bot

Standalone companion service under `bot/`. It uses the Telegram Bot API with `python-telegram-bot` long-polling; it does not alter or operate any other bot.

## Setup

Python 3.10+ is recommended. Install dependencies and export configuration:

```sh
cd bot
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # populate locally; do not commit credentials
export TELEGRAM_BOT_TOKEN='your-bot-token'
python -m bot.app
```

`TELEGRAM_BOT_TOKEN` is mandatory. `ADMIN_USER_IDS` must contain a comma-separated list of Telegram numeric user IDs to enable the protected `/ask`, `/play`, and worker-control commands; an empty list denies these commands (fail-closed). `OPENAI_API_KEY`, `OPENAI_BASE_URL` (defaults to `https://api.openai.com/v1`), and `OPENAI_MODEL` configure `/ask`. `WORKER_BASE_URL` and `WORKER_API_TOKEN` configure voice-call operations. Keep tokens outside source control and inject them using your deployment's secret mechanism. The app avoids logging credentials and request/response bodies.

## Commands

- `/start`, `/help`
- `/ask <text>` sends a chat-completions request to `<OPENAI_BASE_URL>/chat/completions` using the configured model and API key.
- `/play <Telegram file_id|https://audio-url>` sends audio using Telegram's native audio player. Reply to an audio or voice message with `/play` to resend it.
- `/voiceplay <https://audio-url>` asks the worker to play remote audio in a call.
- `/leave` asks the worker to leave the current chat's call. `/voiceplay` starts a stream and PyTgCalls joins the call as part of playback.

**Important:** `/play` sends an audio message to the chat; it is not voice-chat streaming. This bot never joins a group call itself. Call playback requires a separate worker service capable of Telegram voice-chat/MTProto operations and an authorized MTProto user session. Never pass that user session into this bot.

## Worker HTTP contract

The bot POSTs JSON to the following paths relative to `WORKER_BASE_URL`:

- `/play`: `{"chat_id": <Telegram chat id>, "url": "https://..."}`
- `/leave`: `{"chat_id": <Telegram chat id>}`

Each request includes `Authorization: Bearer <WORKER_API_TOKEN>`. The worker validates authorization and returns a 2xx response only after accepting the operation. The worker is an independent service; MTProto credentials are never included in this bot.

## Docker

Build from this directory with `docker build -t telegram-music-assistant .`, then run with the required environment variables injected, for example using `docker run --rm -e TELEGRAM_BOT_TOKEN ...`. Do not bake `.env` or credentials into the image.

## Offline checks

```sh
python -m unittest discover -s tests -v
```

These tests are local-only and make no Telegram, OpenAI, or worker API calls.
