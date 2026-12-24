from qdrant_client import models

from app.config import settings

from app.embeddings.service import embed_query

from app.rag.vector_store import get_qdrant_client


def retrieve_chunks(
    query: str,
    top_k: int | None = None,
    document_ids: list[str] | None = None
) -> list[dict]:

    if not query.strip():
        raise ValueError("Search query cannot be empty.")

    client = get_qdrant_client()

    if not client.collection_exists(
        settings.QDRANT_COLLECTION
    ):
        return []

    query_vector = embed_query(query)

    filters = []

    if document_ids:
        filters.append(
            models.FieldCondition(
                key="document_id",
                match=models.MatchAny(any=document_ids)
            )
        )

    query_filter = (
        models.Filter(must=filters)
        if filters else None
    )

    results = client.query_points(
        collection_name=settings.QDRANT_COLLECTION,
        query=query_vector,
        query_filter=query_filter,
        limit=top_k or settings.RETRIEVAL_TOP_K,
        with_payload=True
    ).points

    retrieved = []

    for result in results:

        payload = result.payload or {}

        retrieved.append({
            "document_id": payload.get("document_id"),
            "document_name": payload.get("document_name"),
            "page_number": payload.get("page_number"),
            "chunk_index": payload.get("chunk_index"),
            "text": payload.get("text", ""),
            "score": float(result.score)
        })

    return retrieved