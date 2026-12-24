from app.rag.loader import load_pdf
from app.rag.splitter import split_pages

from app.embeddings.service import embed_documents

from app.rag.vector_store import (
    upsert_chunks,
    delete_document_vectors
)


def ingest_document(
    document_id: str,
    document_name: str,
    file_path: str
) -> dict:

    try:

        # Step 1: Extract PDF pages.
        pages = load_pdf(file_path)

        # Step 2: Split pages into chunks.
        chunks = split_pages(pages)

        if not chunks:
            raise ValueError(
                "No usable text chunks were generated."
            )

        # Step 3: Add chunk indices.
        for index, chunk in enumerate(chunks):
            chunk["chunk_index"] = index

        # Step 4: Generate local embeddings.
        texts = [
            chunk["text"]
            for chunk in chunks
        ]

        embeddings = embed_documents(texts)

        # Step 5: Replace any old vectors for this document.
        delete_document_vectors(document_id)

        # Step 6: Store new vectors.
        total_chunks = upsert_chunks(
            document_id=document_id,
            document_name=document_name,
            chunks=chunks,
            embeddings=embeddings
        )

        return {
            "success": True,
            "total_pages": len(pages),
            "total_chunks": total_chunks,
            "message": "Document indexed successfully."
        }

    except Exception:

        # Avoid leaving a partial index after a failed ingestion.
        try:
            delete_document_vectors(document_id)
        except Exception:
            pass

        raise