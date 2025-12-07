import os
import time

import uvicorn
from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware

from infra.utils.log_utils import log_info, log_error
from controller.chat_controller import router as chat_router

translation_app = FastAPI(
    title="TRANSLATION_APP"
)

translation_app.include_router(chat_router)

translation_app.add_middleware(
    CORSMiddleware,  # type: ignore
    allow_origins=["*"],  # 或者指定具体的域名列表
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


async def main():
    try:
        config = uvicorn.Config(
            "main:translation_app",
            host=os.getenv("SERVER_HOST"),
            port=8000 if os.name == "nt" else int(os.getenv("SERVER_PORT")),
            log_level="info",
            workers=1,
            timeout_graceful_shutdown=10,
            limit_max_requests=52428800
        )
        server = uvicorn.Server(config)
        log_info(f"===>服务启动完毕......")
        await server.serve()
    except Exception as e:
        log_error(f"===>服务启动错误......", e.__traceback__)
        while True:
            log_info("HOLDING.......")
            time.sleep(10)


if __name__ == "__main__":
    import logging
    import asyncio

    logging.basicConfig(level=logging.DEBUG)
    asyncio.run(main())