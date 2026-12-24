from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.config import settings, MODEL_DIR


@lru_cache(maxsize=1)
def get_embedding_model():

    return SentenceTransformer(
        settings.EMBEDDING_MODEL,
        device=settings.EMBEDDING_DEVICE,
        cache_folder=str(MODEL_DIR)
    )


def embed_documents(texts: list[str]) -> list[list[float]]:

    if not texts:
        return []

    model = get_embedding_model()

    vectors = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=False,
        normalize_embeddings=True
    )

    return vectors.tolist()


def embed_query(text: str) -> list[float]:

    if not text.strip():
        raise ValueError("Query cannot be empty.")

    model = get_embedding_model()

    vector = model.encode(
        text,
        normalize_embeddings=True,
        show_progress_bar=False
    )

    return vector.tolist()