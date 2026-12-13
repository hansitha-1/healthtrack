from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (import so the table is registered)
from app.database import Base, engine
from app.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup: create tables if they don't exist yet.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="HealthTrack API", lifespan=lifespan)
app.include_router(router)