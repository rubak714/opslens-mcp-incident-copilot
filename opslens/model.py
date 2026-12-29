"""Talks to a language model on this computer through Ollama. Nothing leaves the computer."""

import asyncio
import json
import os
import urllib.error
import urllib.request

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
# A small model, so that it runs on a normal computer and incident data never leaves the company.
MODEL = os.environ.get("OPSLENS_MODEL", "qwen3:4b-instruct")
TIMEOUT_SECONDS = 300  # a computer without a graphics card needs time


class ModelUnavailable(Exception):
    pass


def request(path: str, body: dict | None = None, timeout: float = TIMEOUT_SECONDS) -> dict:
    data = json.dumps(body).encode() if body else None
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}{path}", data, timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        raise ModelUnavailable(f"Ollama answers with HTTP {error.code}") from error
    # I turn every technical problem into one simple error, so the other files need only one check.
    except (OSError, ValueError) as error:  # not reachable, too slow, or no valid JSON
        raise ModelUnavailable(f"No answer from Ollama at {OLLAMA_URL}") from error


async def ask(messages: list[dict], tools: list[dict], schema: dict | None = None) -> dict:
    """Send the conversation and return the next message. A schema forces the shape of the text."""
    body = {
        "model": MODEL,
        "messages": messages,
        "tools": tools,
        "stream": False,
        # Always the most likely word, and a limit, so that a run can be repeated and ends.
        "options": {"temperature": 0, "num_ctx": 8192, "num_predict": 700},
    }
    if schema:
        body["format"] = schema
    return (await asyncio.to_thread(request, "/api/chat", body))["message"]


def is_ready() -> bool:
    try:
        models = request("/api/tags", timeout=2)["models"]
    except ModelUnavailable:
        return False
    return MODEL in [model["name"] for model in models]
