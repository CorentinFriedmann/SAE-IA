"""Client de génération Ollama (/api/chat), en flux ou non."""
import json
from collections.abc import Iterator
from dataclasses import dataclass, field

import httpx


class OllamaError(RuntimeError):
    pass


def check(r: httpx.Response) -> None:
    """Comme raise_for_status, mais garde le message d'Ollama (« model … not found, try pulling it first »…)."""
    if r.status_code < 400:
        return
    r.read()
    try:
        message = r.json().get("error") or r.text
    except ValueError:
        message = r.text
    raise OllamaError(f"Ollama {r.status_code} : {message.strip()[:300]}")


@dataclass
class GenerationStats:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    load_ms: float = 0.0
    prompt_eval_ms: float = 0.0
    eval_ms: float = 0.0

    @property
    def tokens_per_s(self) -> float:
        return round(self.completion_tokens / (self.eval_ms / 1000), 2) if self.eval_ms else 0.0

    def as_dict(self) -> dict:
        return {
            "prompt_tokens": self.prompt_tokens,
            "completion_tokens": self.completion_tokens,
            "load_ms": round(self.load_ms, 1),
            "prompt_eval_ms": round(self.prompt_eval_ms, 1),
            "eval_ms": round(self.eval_ms, 1),
            "tokens_per_s": self.tokens_per_s,
        }


@dataclass
class StreamResult:
    """Accumulé pendant le flux ; `stats` est rempli par le dernier message d'Ollama."""
    text: str = ""
    stats: GenerationStats = field(default_factory=GenerationStats)


class OllamaChat:
    def __init__(self, base_url: str, model: str, temperature: float = 0.1, num_ctx: int = 8192,
                 keep_alive: str = "30m", timeout: float = 600):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.options = {"temperature": temperature, "num_ctx": num_ctx, "seed": 42}
        self.keep_alive = keep_alive
        self._client = httpx.Client(timeout=httpx.Timeout(timeout, connect=10))

    def _payload(self, messages: list[dict], stream: bool, model: str | None) -> dict:
        return {"model": model or self.model, "messages": messages, "stream": stream,
                "options": self.options, "keep_alive": self.keep_alive}

    @staticmethod
    def _stats(final: dict) -> GenerationStats:
        ns = 1e6
        return GenerationStats(
            prompt_tokens=final.get("prompt_eval_count", 0),
            completion_tokens=final.get("eval_count", 0),
            load_ms=final.get("load_duration", 0) / ns,
            prompt_eval_ms=final.get("prompt_eval_duration", 0) / ns,
            eval_ms=final.get("eval_duration", 0) / ns,
        )

    def chat(self, messages: list[dict], model: str | None = None) -> tuple[str, GenerationStats]:
        r = self._client.post(f"{self.base_url}/api/chat", json=self._payload(messages, False, model))
        check(r)
        data = r.json()
        return data["message"]["content"], self._stats(data)

    def stream(self, messages: list[dict], result: StreamResult, model: str | None = None) -> Iterator[str]:
        with self._client.stream("POST", f"{self.base_url}/api/chat", json=self._payload(messages, True, model)) as r:
            check(r)
            for line in r.iter_lines():
                if not line:
                    continue
                chunk = json.loads(line)
                if chunk.get("error"):
                    raise OllamaError(chunk["error"])
                token = chunk.get("message", {}).get("content", "")
                if token:
                    result.text += token
                    yield token
                if chunk.get("done"):
                    result.stats = self._stats(chunk)

    def list_models(self) -> list[str]:
        r = self._client.get(f"{self.base_url}/api/tags")
        check(r)
        return [m["name"] for m in r.json().get("models", [])]

    def pull(self, model: str) -> None:
        """Télécharge un modèle dans Ollama (peut prendre plusieurs minutes)."""
        r = self._client.post(f"{self.base_url}/api/pull", json={"model": model, "stream": False},
                              timeout=httpx.Timeout(3600, connect=10))
        check(r)

    def ensure_models(self, *models: str) -> list[str]:
        """Télécharge les modèles absents. Renvoie la liste de ceux qui ont été téléchargés."""
        installed = set(self.list_models())
        pulled = []
        for model in models:
            name = model if ":" in model else f"{model}:latest"
            if name not in installed and model not in installed:
                self.pull(model)
                pulled.append(model)
        return pulled
