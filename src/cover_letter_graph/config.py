"""Central settings, overridable through environment variables / a .env file."""
import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    model: str = os.getenv("LLM_MODEL", "llama3.1")
    base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    num_ctx: int = int(os.getenv("OLLAMA_NUM_CTX", "8192"))
    timeout: float = float(os.getenv("OLLAMA_TIMEOUT", "240"))  # seconds per request
    writer_temperature: float = float(os.getenv("WRITER_TEMPERATURE", "0.7"))
    reviewer_temperature: float = float(os.getenv("REVIEWER_TEMPERATURE", "0.0"))
    pass_score: int = int(os.getenv("PASS_SCORE", "8"))
    max_attempts: int = int(os.getenv("MAX_ATTEMPTS", "3"))


settings = Settings()
