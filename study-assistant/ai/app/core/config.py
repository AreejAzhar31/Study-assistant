from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Configuration for the AI Agent & Search Engine service."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "Study Assistant — AI Agent Service"
    API_V1_PREFIX: str = "/api/v1/ai"

    # --- Provider keys (set these in .env — never commit real keys) ---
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

    # --- MCP server ---
    # The MCP server runs as its own long-lived process launched by an MCP
    # client (Claude Desktop, Cline, MCP Inspector, ...), not by a browser
    # session, so it has no per-request Authorization header to forward.
    # Instead it uses one fixed backend access token for all calls, exactly
    # like a service account. Log in via the backend once and paste that
    # token here.
    MCP_BACKEND_TOKEN: str = ""
    MCP_SERVER_NAME: str = "study-assistant"


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
