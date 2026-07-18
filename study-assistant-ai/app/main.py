import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routes import ai_routes

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "AI Agent & Search Engine for the Personalized Study Assistant. "
        "Runs the retrieval pipeline (Tavily search over trusted educational "
        "domains -> content extraction -> cleaning -> chunking -> Gemini) to "
        "generate study notes, flashcards, cheat sheets, and MCQs, plus a "
        "study-pack-grounded chatbot. Writes results back to the Module 2 "
        "backend via the caller's forwarded JWT."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ai_routes.router, prefix="/api/v1")


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "service": settings.APP_NAME, "docs": "/docs"}


@app.get("/health", tags=["Health"])
def health():
    return {
        "status": "healthy",
        "gemini_configured": bool(settings.GEMINI_API_KEY),
        "tavily_configured": bool(settings.TAVILY_API_KEY),
    }
