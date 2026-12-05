from langchain_ollama import ChatOllama

from .config import settings


def get_llm(temperature: float, model: str | None = None) -> ChatOllama:
    """Local Ollama chat model (llama3.1 by default)."""
    return ChatOllama(
        model=model or settings.model,
        base_url=settings.base_url,
        temperature=temperature,
        num_ctx=settings.num_ctx,
        client_kwargs={"timeout": settings.timeout},
    )
