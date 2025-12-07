import json
from typing import Optional

from fastapi import HTTPException, APIRouter
from langchain_core.messages import HumanMessage
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from pydantic import BaseModel
from sse_starlette import EventSourceResponse

from application.translation_app import build_translation_graph

from handler.event_handler import process_event

router = APIRouter(prefix="/api/v1/agent/chat")


class ChatRequestVO(BaseModel):
    session_id: Optional[str]
    user_input: str


@router.post("/translate/stream")
async def stream_translate(chat_context: ChatRequestVO):
    try:
        async def event_generator():
            try:
                config = {"configurable": {"thread_id": chat_context.session_id}}
                user_input = {"messages": [HumanMessage(content=chat_context.user_input)]}

                check_pointer = MemorySaver()
                checkpoint = check_pointer.get(config)

                config['configurable']['chat_request'] = chat_context.model_dump()
                graph = build_translation_graph()

                # Process the stream
                if checkpoint is None:
                    async for event in graph.astream_events(
                            input=user_input,
                            config=config,
                            version="v2"
                    ):
                        async for chunk in process_event(event):
                            yield chunk
                else:
                    async for event in graph.astream_events(
                            Command(goto="human", resume=user_input),
                            config=config,
                            version="v2"
                    ):
                        async for chunk in process_event(event):
                            yield chunk
                yield "data: [DONE]\n\n"

            except Exception as e:
                error_msg = f"Error during streaming: {str(e)}"
                yield f"data: {json.dumps({'error': error_msg})}\n\n"
                yield "data: [DONE]\n\n"

        # Return streaming response
        return EventSourceResponse(event_generator(),
                                   headers={
                                       "Cache-Control": "no-store, no-transform",
                                       "Connection": "keep-alive",
                                       "X-Timeout": "120"
                                   })

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))