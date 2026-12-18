
import json
import urllib.error
import urllib.request


DEFAULT_MODEL = "qwen2.5:3b-16k"
DEFAULT_OLLAMA_URL = "http://localhost:11434"


class OllamaProvider:
    """Model inference implementation using Ollama."""

    def __init__(
        self,
        model=DEFAULT_MODEL,
        base_url=DEFAULT_OLLAMA_URL,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate(
        self,
        system_prompt,
        user_prompt,
        response_schema,
        temperature=0.0,
        timeout=180,
    ):
        payload = {
            "model": self.model,
            "stream": False,
            "format": response_schema,
            "messages": [
                {
                    "role": "system",
                    "content": system_prompt,
                },
                {
                    "role": "user",
                    "content": user_prompt,
                },
            ],
            "options": {
                "temperature": temperature,
            },
        }

        request = urllib.request.Request(
            url=f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=timeout,
            ) as response:
                response_data = json.loads(
                    response.read().decode("utf-8")
                )

        except urllib.error.HTTPError as error:
            details = error.read().decode(
                "utf-8",
                errors="replace",
            )
            raise RuntimeError(
                f"Ollama returned HTTP {error.code}: {details}"
            ) from error

        except urllib.error.URLError as error:
            raise RuntimeError(
                f"Could not connect to Ollama: {error.reason}"
            ) from error

        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise RuntimeError(
                "Ollama returned an invalid JSON response."
            ) from error

        try:
            return response_data["message"]["content"]

        except (KeyError, TypeError) as error:
            raise RuntimeError(
                "Ollama response did not contain message content."
            ) from error
