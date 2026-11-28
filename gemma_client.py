# Small local Ollama client
import json
import urllib.error
import urllib.request
DEFAULT_URL = "http://localhost:11434/api/chat"
DEFAULT_MODEL = "gemma3:1b"

class OllamaError(RuntimeError):
    pass

def chat(messages, model=DEFAULT_MODEL, base_url=DEFAULT_URL, timeout=180, temperature=0.0):
    payload = {
        "model": model, "messages": messages, "stream": False,
        "format": "json", "options": {"temperature": temperature, "num_ctx": 4096},
    }
    request = urllib.request.Request(
        base_url,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.URLError as error:
        raise OllamaError(
            "Could not connect to Ollama. Start Ollama and check: ollama list"
        ) from error
    except TimeoutError as error:
        raise OllamaError("Gemma timed out. Try fewer targets or increase the timeout.") from error

    try:
        return result["message"]["content"]
    except (KeyError, TypeError) as error:
        raise OllamaError(f"Unexpected Ollama response: {result}") from error

def parse_json_object(text):
    value = (text or "").strip()
    if value.startswith("```"):
        value = value.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
    parsed = json.loads(value)
    if not isinstance(parsed, dict):
        raise ValueError("Gemma response must be a JSON object")
    return parsed
