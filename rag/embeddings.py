import requests


class OllamaEmbeddings:
    def __init__(self, model: str = "nomic-embed-text", host: str = "http://localhost:11434"):
        self.model = model
        self.host = host.rstrip("/")

    def embed(self, text: str) -> list[float]:
        response = requests.post(
            f"{self.host}/api/embed",
            json={"model": self.model, "input": text},
            timeout=120,
        )
        if response.status_code != 200:
            raise RuntimeError(
                f"Ollama embedding request failed ({response.status_code}). "
                "Ensure Ollama is running and the embedding model is installed."
            )
        payload = response.json()
        embeddings = payload.get("embeddings") or []
        if not embeddings:
            raise RuntimeError("Ollama returned no embedding for the text.")
        return embeddings[0]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(text) for text in texts]
