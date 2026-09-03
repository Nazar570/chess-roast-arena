from dataclasses import dataclass
from sentence_transformers import SentenceTransformer
from config import settings

_embedding_model: SentenceTransformer | None = None


@dataclass
class SemanticCacheEntry:
    text: str
    response: str
    strategy: str
    model: str
    embedding: list[float]


class SemanticCache:
    def __init__(self) -> None:
        self._entries: list[SemanticCacheEntry] = []
        self._hits = 0
        self._misses = 0

    def _get_embedding_model(self) -> SentenceTransformer:
        global _embedding_model
        if _embedding_model is None:
            _embedding_model = SentenceTransformer(settings.SEMANTIC_EMBEDDING_MODEL)
        return _embedding_model

    def _embed(self, text: str) -> list[float]:
        model = self._get_embedding_model()
        return model.encode(text, normalize_embeddings=True).tolist()

    def _cosine_similarity(self, left: list[float], right: list[float]) -> float:
        return sum(left_value * right_value for left_value, right_value in zip(left, right))

    def get(self, text: str, strategy: str, model: str) -> str | None:
        if not settings.SEMANTIC_CACHE_ENABLED:
            self._misses += 1
            return None
        embedding = self._embed(text)
        eligible_entries = [
            entry
            for entry in self._entries
            if entry.strategy == strategy and entry.model == model
        ]
        if not eligible_entries:
            self._misses += 1
            return None
        best_entry = max(
            eligible_entries,
            key=lambda entry: self._cosine_similarity(embedding, entry.embedding),
        )
        similarity = self._cosine_similarity(embedding, best_entry.embedding)
        if similarity < settings.SEMANTIC_CACHE_THRESHOLD:
            self._misses += 1
            return None
        self._hits += 1
        return best_entry.response

    def set(self, text: str, response: str, strategy: str, model: str) -> None:
        embedding = self._embed(text)
        self._entries.append(
            SemanticCacheEntry(
                text=text,
                response=response,
                strategy=strategy,
                model=model,
                embedding=embedding,
            )
        )

    def stats(self) -> tuple[int, int]:
        return self._hits, self._misses
