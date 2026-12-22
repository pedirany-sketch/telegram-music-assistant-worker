# Telegram Music Worker

This is a separate FastAPI service that uses a **Pyrogram MTProto user client** with PyTgCalls. It is not the Bot API service and contains no bot-token login path.

> **Security warning — session strings are account credentials.** `TELEGRAM_SESSION_STRING` grants access to the Telegram user account. Treat it like a password: store it only in a secret manager, never commit it, paste it into logs, or share it. Restrict who can access this worker and use TLS/network-level controls in addition to its bearer secret. A leaked session string should be revoked by terminating that Telegram session.
>
> **A Bot API token alone cannot join Telegram voice chats.** This worker requires an MTProto user session, `API_ID`, and `API_HASH`; do not pass a bot token as a substitute.

## Configuration

Set these secrets in the worker's runtime environment (not in source files):

- `API_ID`: numeric Telegram API ID
- `API_HASH`: Telegram API hash
- `TELEGRAM_SESSION_STRING`: Pyrogram user session string
- `WORKER_API_TOKEN`: high-entropy bearer secret required for control endpoints

If the MTProto settings are absent or invalid, the service stays up for health checks but refuses call-control requests with HTTP 503. A configured `WORKER_API_TOKEN` is required independently for all call-control routes.

## Run

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000
```

The Docker image installs `ffmpeg` and runs as an unprivileged user. Supply secrets through your deployment's secret mechanism; do not bake them into the image.

## HTTP API

`GET /healthz` is unauthenticated and returns `{"status":"ok"}`, `{"status":"unconfigured"}`, or `{"status":"unavailable"}` without revealing configuration values.

All other routes require `Authorization: Bearer <WORKER_API_TOKEN>`:

- `POST /play` — JSON body `{"chat_id": -1001234567890, "url": "https://example.invalid/audio"}`; plays the URL using PyTgCalls v2, joining the call as playback starts.
- `POST /stop` — JSON body `{"chat_id": -1001234567890}`; stop the active stream using PyTgCalls v2's `leave_call` operation (which disconnects from that call).
- `POST /leave` — JSON body `{"chat_id": -1001234567890}`; explicitly leave the voice chat without expressing playback intent. Both operations disconnect from the call in the current PyTgCalls API.

Errors are returned without exposing upstream exception text or secret-bearing client details. Do not expose this control API directly to the public internet without TLS and appropriate network restrictions.

## Tests

```sh
python -m unittest discover -s tests -v
```

The package pins `py-tgcalls==2.3.0` (the v2 release line) with the Pyrogram MTProto extra dependencies and `pyrogram==2.0.106`. No live Telegram connection is needed for unit tests.
