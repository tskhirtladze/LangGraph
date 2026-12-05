"""Helpers that keep the project independent of the exact CV / vacancy structure."""
import json
from pathlib import Path
from typing import Any


def load_json(path: str | Path) -> dict[str, Any]:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"File not found: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON: {exc}") from exc


def _is_empty(value: Any) -> bool:
    if value is None or value == "" or value == [] or value == {}:
        return True
    if isinstance(value, dict):
        return all(_is_empty(v) for k, v in value.items() if not str(k).startswith("_"))
    if isinstance(value, list):
        return all(_is_empty(v) for v in value)
    return False


def to_text(data: Any, indent: int = 0) -> str:
    """Render ANY JSON structure as readable text. Empty values and '_keys' are skipped,
    so adding/removing/renaming CV or vacancy fields needs no code changes."""
    pad = "  " * indent
    lines: list[str] = []
    if isinstance(data, dict):
        for key, value in data.items():
            if str(key).startswith("_") or _is_empty(value):
                continue
            label = str(key).replace("_", " ").strip().capitalize()
            if isinstance(value, (dict, list)):
                lines.append(f"{pad}{label}:")
                lines.append(to_text(value, indent + 1))
            else:
                lines.append(f"{pad}{label}: {value}")
    elif isinstance(data, list):
        for item in data:
            if _is_empty(item):
                continue
            if isinstance(item, (dict, list)):
                lines.append(f"{pad}-")
                lines.append(to_text(item, indent + 1))
            else:
                lines.append(f"{pad}- {item}")
    else:
        lines.append(f"{pad}{data}")
    return "\n".join(line for line in lines if line.strip())


def text_of(response: Any) -> str:
    """Extract plain text from a chat-model response (string or content blocks)."""
    content = getattr(response, "content", response)
    if isinstance(content, list):
        content = "".join(
            block.get("text", "") if isinstance(block, dict) else str(block) for block in content
        )
    return str(content).strip()


def invoke_structured(runnable, messages: list, retries: int = 3):
    """Call a structured-output runnable; retry if the local model returns invalid/incomplete JSON."""
    from langchain_core.messages import HumanMessage

    last_error: Exception | None = None
    for _ in range(retries):
        try:
            result = runnable.invoke(messages)
            if result is not None:
                return result
            last_error = ValueError("Model returned no structured output")
        except Exception as exc:  # pydantic validation / JSON parse errors
            last_error = exc
        messages = [*messages, HumanMessage("Your previous answer was not valid. Reply again with ONLY valid JSON matching the schema.")]
    raise RuntimeError(f"Structured output failed after {retries} attempts: {last_error}")
