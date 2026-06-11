"""FastAPI application entry point."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import models  # noqa: F401
from app.api.routes import auth, vapi, web
from app.core.database import Base, engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except Exception as exc:  # noqa: BLE001
        print(f"[startup] table creation skipped: {exc}")
    yield


app = FastAPI(
    title="Dental Receptionist API",
    description="AI voice receptionist for dental clinics.",
    version="0.1.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

app.include_router(auth.router)
app.include_router(web.router, tags=["web"])
app.include_router(vapi.router)


@app.get("/api/status")
def api_status():
    return {"service": "dental-receptionist", "status": "ok"}


@app.get("/health")
def health():
    return {"status": "ok"}