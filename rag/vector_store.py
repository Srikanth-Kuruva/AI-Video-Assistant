from pathlib import Path
import chromadb

from rag.embeddings import OllamaEmbeddings


class VideoVectorStore:
    def __init__(self, persist_directory: str | Path,
                 embedding_model: str = "nomic-embed-text",
                 ollama_host: str = "http://localhost:11434"):
        self.persist_directory = str(persist_directory)
        self.client = chromadb.PersistentClient(path=self.persist_directory)
        self.embeddings = OllamaEmbeddings(embedding_model, ollama_host)

    def collection_name(self, video_id: str) -> str:
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in video_id)
        return f"video_{safe[:100]}"

    def exists(self, video_id: str) -> bool:
        name = self.collection_name(video_id)
        return any(collection.name == name for collection in self.client.list_collections())

    def index_chunks(self, chunks: list[dict], video_id: str) -> int:
        name = self.collection_name(video_id)
        try:
            self.client.delete_collection(name)
        except Exception:
            pass
        collection = self.client.create_collection(name)
        documents = [chunk["text"] for chunk in chunks]
        ids = [f"{video_id}_{index}" for index in range(len(documents))]
        metadatas = [{
            "video_id": video_id,
            "start": float(chunk["start"]),
            "end": float(chunk["end"]),
            "source": chunk["source"],
            "language": str(chunk.get("language") or ""),
        } for chunk in chunks]
        vectors = self.embeddings.embed_documents(documents)
        collection.add(ids=ids, documents=documents, metadatas=metadatas, embeddings=vectors)
        return len(documents)

    def retrieve(self, video_id: str, question: str, k: int = 5) -> list[dict]:
        if not self.exists(video_id):
            return []
        collection = self.client.get_collection(self.collection_name(video_id))
        question_embedding = self.embeddings.embed(question)
        result = collection.query(
            query_embeddings=[question_embedding],
            n_results=min(k, collection.count()),
            include=["documents", "metadatas", "distances"],
        )
        documents = result["documents"][0]
        metadatas = result["metadatas"][0]
        distances = result["distances"][0] if result.get("distances") else [None] * len(documents)
        return [
            {"text": text, "metadata": metadata, "distance": distance}
            for text, metadata, distance in zip(documents, metadatas, distances)
        ]

    def delete_video(self, video_id: str) -> None:
        name = self.collection_name(video_id)
        try:
            self.client.delete_collection(name)
        except Exception:
            pass
