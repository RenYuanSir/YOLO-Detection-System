import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"

import torch
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from app.api.router import api_router
from app.config import settings
from app.utils.logger import setup_logging
from app.utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging()
    logger.info("Application starting up")
    yield
    from app.services.stream_manager import StreamManager
    StreamManager().stop()
    logger.info("Application shutting down")


app = FastAPI(
    title=settings.WINDOW_TITLE,
    version="2.0.0",
    lifespan=lifespan,
)

app.include_router(api_router)

model_loaded = settings.MODEL_PATH.exists()


@app.get("/health")
def health_check():
    return {
        "status": "ok" if model_loaded else "model_missing",
        "cuda_available": torch.cuda.is_available(),
        "model_loaded": model_loaded,
    }


# Serve built Vite frontend from web/dist/ if available (local dev / fallback)
web_dist = settings.WEB_DIR / "dist"
if web_dist.exists():
    app.mount("/static", StaticFiles(directory=web_dist), name="static")

    @app.get("/")
    def serve_index():
        return FileResponse(web_dist / "index.html")
