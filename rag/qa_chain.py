import requests


class OllamaQA:
    def __init__(self, model: str = "llama3.2:3b", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host.rstrip("/")

    def generate(self, prompt: str, temperature: float = 0.2) -> str:
        response = requests.post(
            f"{self.host}/api/chat",
            json={
                "model": self.model,
                "stream": False,
                "options": {"temperature": temperature},
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=300,
        )
        if response.status_code != 200:
            raise RuntimeError(
                f"Ollama generation failed ({response.status_code}). "
                "Ensure Ollama is running and the chat model is installed."
            )
        payload = response.json()
        message = payload.get("message") or {}
        answer = message.get("content", "").strip()
        if not answer:
            raise RuntimeError("Ollama returned an empty response.")
        return answer
