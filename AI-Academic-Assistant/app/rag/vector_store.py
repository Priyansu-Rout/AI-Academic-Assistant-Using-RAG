from functools import lru_cache
from uuid import uuid4

from qdrant_client import QdrantClient, models

from app.config import (
    QDRANT_DIR,
    settings,
    create_storage_directories
)


@lru_cache(maxsize=1)
def get_qdrant_client():

    create_storage_directories()

    return QdrantClient(
        path=str(QDRANT_DIR.resolve())
    )


def initialize_collection():

    client = get_qdrant_client()

    collection_name = settings.QDRANT_COLLECTION

    if not client.collection_exists(collection_name):

        client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=settings.EMBEDDING_DIMENSION,
                distance=models.Distance.COSINE
            )
        )

    return collection_name


def upsert_chunks(
    document_id: str,
    document_name: str,
    chunks: list[dict],
    embeddings: list[list[float]]
):

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Chunk and embedding counts do not match."
        )

    if not chunks:
        return 0

    client = get_qdrant_client()

    collection_name = initialize_collection()

    points = []

    for chunk, embedding in zip(chunks, embeddings):

        points.append(
            models.PointStruct(
                id=str(uuid4()),
                vector=embedding,
                payload={
                    "document_id": document_id,
                    "document_name": document_name,
                    "page_number": chunk["page_number"],
                    "chunk_index": chunk["chunk_index"],
                    "start_index": chunk["start_index"],
                    "text": chunk["text"]
                }
            )
        )

    client.upload_points(
        collection_name=collection_name,
        points=points,
        batch_size=64,
        parallel=1,
        wait=True
    )

    return len(points)


def delete_document_vectors(document_id: str):

    client = get_qdrant_client()

    collection_name = settings.QDRANT_COLLECTION

    if not client.collection_exists(collection_name):
        return

    client.delete(
        collection_name=collection_name,
        points_selector=models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="document_id",
                        match=models.MatchValue(
                            value=document_id
                        )
                    )
                ]
            )
        ),
        wait=True
    )


def get_vector_count():

    client = get_qdrant_client()

    collection_name = settings.QDRANT_COLLECTION

    if not client.collection_exists(collection_name):
        return 0

    info = client.get_collection(collection_name)

    return info.points_count or 0