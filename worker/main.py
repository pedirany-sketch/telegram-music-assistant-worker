"""Separate MTProto user-client worker for Telegram voice chats.

This process deliberately has no Bot API dependency or bot-token code path.
"""
from __future__ import annotations

import asyncio
import hmac
import os
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncIterator, Optional

from fastapi import Depends, FastAPI, Header, HTTPException, Request, status
from pydantic import BaseModel, Field


@dataclass(frozen=True)
class Settings:
    api_id: Optional[int]
    api_hash: Optional[str]
    session_string: Optional[str]
    worker_api_token: Optional[str]

    @property
    def client_configured(self) -> bool:
        return bool(self.api_id and self.api_hash and self.session_string)

    @classmethod
    def from_env(cls) -> "Settings":
        raw_api_id = os.getenv("API_ID", "").strip()
        try:
            api_id = int(raw_api_id) if raw_api_id else None
        except ValueError:
            api_id = None
        return cls(
            api_id=api_id,
            api_hash=os.getenv("API_HASH") or None,
            session_string=os.getenv("TELEGRAM_SESSION_STRING") or None,
            worker_api_token=os.getenv("WORKER_API_TOKEN") or None,
        )


class JoinRequest(BaseModel):
    chat_id: int


class PlayRequest(BaseModel):
    chat_id: int
    url: str = Field(min_length=1, max_length=4096)


class WorkerRuntime:
    def __init__(self) -> None:
        self.settings = Settings.from_env()
        self.client = None
        self.calls = None
        self.started = False
        self.active_chat_ids: set[int] = set()
        self._chat_locks: dict[int, asyncio.Lock] = {}

    @asynccontextmanager
    async def transition(self, chat_id: int) -> AsyncIterator[None]:
        """Serialize call-control operations for one chat."""
        lock = self._chat_locks.get(chat_id)
        if lock is None:
            lock = self._chat_locks[chat_id] = asyncio.Lock()
        async with lock:
            yield

    async def start(self) -> None:
        if not self.settings.client_configured:
            return
        try:
            # Imports are deferred so the unauthenticated health endpoint can run
            # even when the optional Telegram packages are not installed.
            from pyrogram import Client
            from pytgcalls import PyTgCalls

            assert self.settings.api_id is not None
            self.client = Client(
                "music_worker",
                api_id=self.settings.api_id,
                api_hash=self.settings.api_hash,
                session_string=self.settings.session_string,
                in_memory=True,
            )
            await self.client.start()
            self.calls = PyTgCalls(self.client)
            await self.calls.start()
            self.started = True
        except Exception:
            # Avoid logging exception details: upstream exceptions can contain
            # identifying/session-related data. Keep the process safely unusable.
            self.calls = None
            if self.client is not None:
                try:
                    await self.client.stop()
                except Exception:
                    pass
            self.client = None
            self.started = False

    async def shutdown(self) -> None:
        calls, client = self.calls, self.client
        self.calls = None
        self.client = None
        self.started = False
        if calls is not None:
            for chat_id in tuple(self.active_chat_ids):
                try:
                    await calls.leave_call(chat_id)
                except Exception:
                    pass
        self.active_chat_ids.clear()
        if client is not None:
            try:
                await client.stop()
            except Exception:
                pass


def verify_bearer(authorization: Optional[str], expected: Optional[str]) -> bool:
    """Constant-time check for a well-formed Bearer credential."""
    if not expected or not authorization:
        return False
    scheme, separator, supplied = authorization.partition(" ")
    if not separator or scheme.lower() != "bearer" or not supplied:
        return False
    return hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8"))


def create_app(runtime: Optional[WorkerRuntime] = None) -> FastAPI:
    runtime = runtime or WorkerRuntime()

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        await runtime.start()
        app.state.runtime = runtime
        try:
            yield
        finally:
            await runtime.shutdown()

    app = FastAPI(title="Telegram Music Worker", lifespan=lifespan)
    app.state.runtime = runtime

    async def authorize(
        request: Request,
        authorization: Optional[str] = Header(default=None),
    ) -> None:
        current: WorkerRuntime = request.app.state.runtime
        if not verify_bearer(authorization, current.settings.worker_api_token):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Unauthorized",
                headers={"WWW-Authenticate": "Bearer"},
            )

    def ready(request: Request) -> WorkerRuntime:
        current: WorkerRuntime = request.app.state.runtime
        if not current.settings.client_configured or not current.started or current.calls is None:
            raise HTTPException(status_code=503, detail="Worker is not configured or unavailable")
        return current

    @app.get("/healthz")
    async def healthz(request: Request):
        current: WorkerRuntime = request.app.state.runtime
        state = "ok" if current.started else "unconfigured" if not current.settings.client_configured else "unavailable"
        return {"status": state}

    @app.post("/play", dependencies=[Depends(authorize)])
    async def play(body: PlayRequest, request: Request):
        current = ready(request)
        async with current.transition(body.chat_id):
            try:
                await current.calls.play(body.chat_id, body.url)
                current.active_chat_ids.add(body.chat_id)
            except Exception:
                raise HTTPException(status_code=502, detail="Could not play media") from None
        return {"status": "playing", "chat_id": body.chat_id}

    @app.post("/stop", dependencies=[Depends(authorize)])
    async def stop(body: JoinRequest, request: Request):
        current = ready(request)
        async with current.transition(body.chat_id):
            try:
                await current.calls.leave_call(body.chat_id)
                current.active_chat_ids.discard(body.chat_id)
            except Exception:
                raise HTTPException(status_code=502, detail="Could not stop playback") from None
        return {"status": "stopped", "chat_id": body.chat_id}

    @app.post("/leave", dependencies=[Depends(authorize)])
    async def leave(body: JoinRequest, request: Request):
        current = ready(request)
        async with current.transition(body.chat_id):
            try:
                await current.calls.leave_call(body.chat_id)
                current.active_chat_ids.discard(body.chat_id)
            except Exception:
                raise HTTPException(status_code=502, detail="Could not leave voice call") from None
        return {"status": "left", "chat_id": body.chat_id}

    return app


app = create_app()
