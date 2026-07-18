from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.middleware.error_handlers import register_error_handlers
from app.routes import (
    auth_routes,
    chat_routes,
    cheat_sheet_routes,
    favorite_routes,
    flashcard_routes,
    note_routes,
    progress_routes,
    resource_routes,
    search_history_routes,
    study_pack_routes,
    subject_routes,
    topic_routes,
    user_routes,
)

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "REST API for the Personalized Study Assistant. This service exposes "
        "authentication, subjects, topics, study packs, notes, flashcards, "
        "cheat sheets, resources, favorites, progress, and chat/search history. "
        "It intentionally contains NO AI generation logic — the `regenerate` "
        "notes endpoint and chat message endpoints are placeholders ready for "
        "the AI module to call into."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_error_handlers(app)

api_prefix = settings.API_V1_PREFIX
app.include_router(auth_routes.router, prefix=api_prefix)
app.include_router(user_routes.router, prefix=api_prefix)
app.include_router(subject_routes.router, prefix=api_prefix)
app.include_router(topic_routes.router, prefix=api_prefix)
app.include_router(study_pack_routes.router, prefix=api_prefix)
app.include_router(note_routes.router, prefix=api_prefix)
app.include_router(flashcard_routes.router, prefix=api_prefix)
app.include_router(cheat_sheet_routes.router, prefix=api_prefix)
app.include_router(resource_routes.router, prefix=api_prefix)
app.include_router(favorite_routes.router, prefix=api_prefix)
app.include_router(progress_routes.router, prefix=api_prefix)
app.include_router(search_history_routes.router, prefix=api_prefix)
app.include_router(chat_routes.router, prefix=api_prefix)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "service": settings.APP_NAME, "docs": "/docs"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
