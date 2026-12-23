from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import engine, Base
from app import models

from app.routers.auth import router as auth_router
from app.routers.eval import router as eval_router
from app.routers.commerce import router as commerce_router

from app.mcp_server import mcp, mcp_http_app


@asynccontextmanager
async def lifespan(app: FastAPI):

    Base.metadata.create_all(bind=engine)

    async with mcp.session_manager.run():
        yield


app = FastAPI(
    title="Twiggy Genie API",
    description="AI-powered food ordering platform",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/")
def home():
    return {
        "message": "Welcome to Twiggy Genie!",
        "status": "Backend is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/db-health")
def database_health():

    try:
        with engine.connect():
            return {"database": "connected"}

    except Exception as e:
        return {
            "database": "disconnected",
            "error": str(e)
        }


app.include_router(auth_router)
app.include_router(eval_router)
app.include_router(commerce_router)


# Mount MCP after the existing API routes.
app.mount("/", mcp_http_app)