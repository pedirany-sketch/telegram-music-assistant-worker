# External documentation notes

These references informed the companion service architecture and compatibility checks (consulted 2026-12-22):

- Telegram Bot API: https://core.telegram.org/bots/api — lists `sendAudio` for audio files shown in Telegram clients' music player; this is Bot API file delivery, not an API to join/stream group calls. `sendAudio` accepts audio files, and files can be resent by bot-specific `file_id`.
- PyTgCalls project: https://github.com/pytgcalls/pytgcalls — describes an MTProto/WebRTC client for group voice calls; supports Pyrogram/Telethon/Hydrogram and group-call playback controls; requires Python 3.10+ and an MTProto client/API key.
- PyTgCalls 2.3.0 release: https://pypi.org/project/py-tgcalls/2.3.0/ — v2 example starts `PyTgCalls(client)` then plays a URL for a chat; requires Python >=3.10. Installed package introspection verified `start`, `play`, and `leave_call` expose async original methods; there is no public `join_call` or `stop` method in the pinned class. For this version, `play(chat_id, url)` joins/starts call playback, and `leave_call(chat_id)` leaves/stops it.
- Pyrogram authorization: https://docs.pyrogram.org/start/auth — MTProto user authorization uses `api_id`, `api_hash` and a user session file/string. Bot-token login still needs API ID/hash, but using a user session is distinct from Bot API bot-token operation.
- Railway monorepo guide: https://docs.railway.com/guides/monorepo — isolated services can be deployed from one GitHub monorepo by setting each service's root directory; Railway config paths may need absolute paths from repo root.
