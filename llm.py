"""Pluggable LLM backends so the SAME app runs locally and in the cloud.

* HuggingFaceBackend - hosted Inference API (works on Streamlit Cloud / HF Spaces, needs HF_TOKEN)
* OllamaBackend      - local models (works only on your own machine; a cloud server cannot reach it)
* DemoBackend        - no model at all; returns a fixed example so a deployed URL always works
"""
from typing import Iterator, List

DEFAULT_HF_MODEL = "Qwen/Qwen2.5-Coder-32B-Instruct"
DEFAULT_OLLAMA_MODEL = "codellama:7b"

HF = "Hugging Face Inference (cloud)"
OLLAMA = "Ollama (local machine only)"
DEMO = "Demo (no AI model)"
BACKENDS = [HF, OLLAMA, DEMO]


class BackendError(RuntimeError):
    """Friendly, user-facing error."""


class DemoBackend:
    name = DEMO

    def complete(self, messages: List[dict]) -> str:
        user = messages[-1]["content"]
        task = user.split("\n", 1)[0].replace("TASK:", "").strip()
        return (
            "> **Demo mode** - no AI model is connected, so this is a fixed example response.\n"
            "> Add an `HF_TOKEN` secret to the deployment to get real answers.\n\n"
            f"## Approach\nYou asked: *{task}*. A real model would analyse your input here.\n\n"
            "## Code\n```python\ndef is_prime(n: int) -> bool:\n"
            "    \"\"\"Return True if n is a prime number.\"\"\"\n"
            "    if n < 2:\n        return False\n"
            "    return all(n % i for i in range(2, int(n ** 0.5) + 1))\n```\n\n"
            "## Example Usage\n```python\nprint(is_prime(7))   # True\nprint(is_prime(10))  # False\n```\n"
        )

    def stream(self, messages: List[dict]) -> Iterator[str]:
        text = self.complete(messages)
        for i in range(0, len(text), 24):
            yield text[i:i + 24]


class HuggingFaceBackend:
    name = HF

    def __init__(self, token: str, model: str = DEFAULT_HF_MODEL, temperature: float = 0.2,
                 max_tokens: int = 900, client=None):
        if not token and client is None:
            raise BackendError("No Hugging Face token found. Add a secret named HF_TOKEN "
                               "(Streamlit Cloud: App settings -> Secrets; HF Space: Settings -> Secrets).")
        if client is None:
            from huggingface_hub import InferenceClient
            client = InferenceClient(model=model, token=token)
        self.client, self.model = client, model
        self.temperature, self.max_tokens = temperature, max_tokens

    def _friendly(self, exc: Exception) -> BackendError:
        text = str(exc)
        low = text.lower()
        if "401" in low or "unauthorized" in low or "invalid" in low and "token" in low:
            return BackendError("Hugging Face rejected the token (401). Check that HF_TOKEN is valid.")
        if "429" in low or "rate limit" in low or "quota" in low:
            return BackendError("Hugging Face rate limit / free quota reached. Wait a bit and retry.")
        if "404" in low or "not found" in low or "not supported" in low:
            return BackendError(f"Model '{self.model}' is not available through the Inference API right now. "
                                "Pick another model in the sidebar.")
        return BackendError(f"Hugging Face request failed: {text}")

    def complete(self, messages: List[dict]) -> str:
        try:
            r = self.client.chat_completion(messages=messages, max_tokens=self.max_tokens,
                                            temperature=self.temperature)
            return r.choices[0].message.content or ""
        except BackendError:
            raise
        except Exception as exc:  # noqa: BLE001
            raise self._friendly(exc) from exc

    def stream(self, messages: List[dict]) -> Iterator[str]:
        try:
            for chunk in self.client.chat_completion(messages=messages, max_tokens=self.max_tokens,
                                                     temperature=self.temperature, stream=True):
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        except Exception as exc:  # noqa: BLE001
            raise self._friendly(exc) from exc


class OllamaBackend:
    name = OLLAMA

    def __init__(self, model: str = DEFAULT_OLLAMA_MODEL, host: str = "http://localhost:11434",
                 temperature: float = 0.2, client=None):
        if client is None:
            try:
                import ollama
            except ImportError as exc:
                raise BackendError("The 'ollama' package is not installed. Run: pip install -r "
                                   "requirements-local.txt") from exc
            client = ollama.Client(host=host)
        self.client, self.model, self.temperature = client, model, temperature

    def _err(self, exc: Exception) -> BackendError:
        return BackendError("Could not reach Ollama. Ollama only works when the app runs on the same "
                            f"machine (use 'Hugging Face' or 'Demo' on a deployed URL). Details: {exc}")

    def complete(self, messages: List[dict]) -> str:
        try:
            r = self.client.chat(model=self.model, messages=messages,
                                 options={"temperature": self.temperature})
            return r["message"]["content"] or ""
        except Exception as exc:  # noqa: BLE001
            raise self._err(exc) from exc

    def stream(self, messages: List[dict]) -> Iterator[str]:
        try:
            for c in self.client.chat(model=self.model, messages=messages, stream=True,
                                      options={"temperature": self.temperature}):
                yield c["message"]["content"] or ""
        except Exception as exc:  # noqa: BLE001
            raise self._err(exc) from exc


def default_backend_name(hf_token: str) -> str:
    """Cloud-friendly default: real model if a token exists, otherwise the demo."""
    return HF if hf_token else DEMO


def make_backend(name: str, *, hf_token: str = "", hf_model: str = DEFAULT_HF_MODEL,
                 ollama_model: str = DEFAULT_OLLAMA_MODEL, ollama_host: str = "http://localhost:11434",
                 temperature: float = 0.2):
    if name == HF:
        return HuggingFaceBackend(hf_token, hf_model, temperature)
    if name == OLLAMA:
        return OllamaBackend(ollama_model, ollama_host, temperature)
    if name == DEMO:
        return DemoBackend()
    raise BackendError(f"Unknown backend: {name}")
