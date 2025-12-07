import json
from enum import Enum
from typing import Dict


class EventType(str, Enum):
    ON_CHAT_MODEL_START = "on_chat_model_start"
    ON_CHAT_MODEL_STREAM = "on_chat_model_stream"
    ON_CHAT_MODEL_END = "on_chat_model_end"
    ON_LLM_START = "on_llm_start"
    ON_LLM_STREAM = "on_llm_stream"
    ON_LLM_END = "on_llm_end"
    ON_CHAIN_START = "on_chain_start"
    ON_CHAIN_STREAM = "on_chain_stream"
    ON_CHAIN_END = "on_chain_end"
    ON_TOOL_START = "on_tool_start"
    ON_TOOL_END = "on_tool_end"
    ON_RETRIEVER_START = "on_retriever_start"
    ON_RETRIEVER_END = "on_retriever_end"
    ON_PROMPT_START = "on_prompt_start"
    ON_PROMPT_END = "on_prompt_end"

async def process_event(event: Dict):
    try:
        event_type = event.get("event", "")
        if (event_type == EventType.ON_CHAT_MODEL_STREAM
                and event['metadata']['langgraph_node'] in ['translate_product_to_dev','translate_dev_to_product']):
            print()
            yield json.dumps({'content':event['data']['chunk'].content},ensure_ascii=False)
        # else:
        #     yield ""
    except Exception as e:
        print(e)
        raise e