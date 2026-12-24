import asyncio
import json
import uuid
from fastapi import APIRouter, Depends, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from app.models import User
from app.services.auth_dependencies import get_current_user, bearer_scheme
from app.services.agent import run_genie_turn

router = APIRouter(prefix="/api/chat", tags=["Genie Chat"])

class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    conversation_id: str | None = Field(default=None, max_length=100)

@router.post("")
async def chat(
    body: ChatRequest,
    user: User = Depends(get_current_user),
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme)
):
    conversation_id = body.conversation_id or str(uuid.uuid4())

    async def event_stream():
        queue: asyncio.Queue = asyncio.Queue()
        finished = object()

        async def emit(event: str, data: dict):
            await queue.put((event, data))

        async def work():
            try:
                await run_genie_turn(
                    user=user,
                    bearer_token=credentials.credentials,
                    conversation_id=conversation_id,
                    message=body.message.strip(),
                    emit=emit
                )
            except Exception as exc:
                await emit("error", {"message": str(exc)})
            finally:
                await queue.put(finished)

        task = asyncio.create_task(work())
        try:
            while True:
                item = await queue.get()
                if item is finished:
                    break
                event, data = item
                yield f"event: {event}\ndata: {json.dumps(data, ensure_ascii=False, default=str)}\n\n"
        finally:
            if not task.done():
                task.cancel()
            await asyncio.gather(task, return_exceptions=True)

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no"
        }
    )
