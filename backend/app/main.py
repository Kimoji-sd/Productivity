from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import (
    chat,
    commitments,
    dashboard,
    focus,
    goals,
    habits,
    misc,
    plans,
    projects,
    reviews,
    tasks,
)
from app.core.config import settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Productivity OS", version="1.0.0", lifespan=lifespan)

origins = [o.strip() for o in settings.cors_origins.split(",")]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

prefix = "/api"

for module in [goals, projects, tasks, habits, commitments, plans, reviews, focus, misc, dashboard, chat]:
    app.include_router(module.router, prefix=prefix)


@app.get("/health")
def health():
    return {"status": "ok"}
