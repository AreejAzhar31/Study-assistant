from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration for the AI Agent & Search Engine service."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Study Assistant — AI Agent Service"
    API_V1_PREFIX: str = "/api/v1/ai"

   # --- Provider keys (set these in .env — never commit real keys) ---
    # Originally spec'd with Gemini; swapped to Groq (LangChain-supported,
    # OpenAI-compatible free tier) after hitting a zero-quota wall on a
    # Gemini free-tier key. Nothing else in the pipeline changed — only
    # which LLM the generation/chat services call.
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    TAVILY_API_KEY: str = ""

    # --- Backend (Module 2) integration ---
    BACKEND_BASE_URL: str = "http://localhost:8000/api/v1"
    BACKEND_REQUEST_TIMEOUT: float = 20.0

    # --- Search behavior ---
    TAVILY_MAX_RESULTS: int = 8
    TRUSTED_DOMAINS: list[str] = [
        "simplilearn.com",
        "greatlearning.in",
        "freecodecamp.org",
        "geeksforgeeks.org",
        "w3schools.com",
        "developer.mozilla.org",
        "khanacademy.org",
        "ocw.mit.edu",
        "learn.microsoft.com",
        "cs50.harvard.edu",
        "udemy.com",
    ]
    # Sources that are free/trusted even on generally-paid platforms.
    UDEMY_FREE_PATH_HINTS: list[str] = ["/course/", "free-course", "free-tutorial"]

    # --- Pipeline tuning ---
    CHUNK_SIZE: int = 1800
    CHUNK_OVERLAP: int = 200
    MAX_SOURCES_TO_EXTRACT: int = 5
    GENERATION_TEMPERATURE: float = 0.3
    CHAT_TEMPERATURE: float = 0.2

    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:8000"]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
