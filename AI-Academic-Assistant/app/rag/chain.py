from app.rag.retriever import retrieve_chunks

from app.rag.prompt_builder import (
    SYSTEM_PROMPT,
    build_rag_prompt
)

from app.rag.citations import build_citations


def ask_rag(
    manager,
    question: str,
    chat_history: list[dict] | None = None,
    document_ids: list[str] | None = None,
    top_k: int = 5
) -> dict:

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    # 1. Retrieve relevant document chunks.
    chunks = retrieve_chunks(
        query=question,
        top_k=top_k,
        document_ids=document_ids
    )

    # 2. Do not call the LLM without relevant document context.
    if not chunks:

        return {
            "answer": (
                "I couldn't find relevant information in your "
                "uploaded documents. Try rephrasing your question "
                "or uploading a document covering this topic."
            ),
            "sources": [],
            "retrieved_chunks": []
        }

    # 3. Build the RAG prompt.
    prompt = build_rag_prompt(
        question=question,
        retrieved_chunks=chunks,
        chat_history=chat_history
    )

    # 4. Generate the answer using the active provider.
    answer = manager.generate(
        prompt=prompt,
        system_prompt=SYSTEM_PROMPT
    )

    # 5. Build source citations.
    citations = build_citations(chunks)

    return {
        "answer": answer,
        "sources": citations,
        "retrieved_chunks": chunks
    }


def stream_rag(
    manager,
    question: str,
    chat_history: list[dict] | None = None,
    document_ids: list[str] | None = None,
    top_k: int = 5
):

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    chunks = retrieve_chunks(
        query=question,
        top_k=top_k,
        document_ids=document_ids
    )

    if not chunks:

        yield {
            "type": "answer",
            "content": (
                "I couldn't find relevant information in your "
                "uploaded documents."
            )
        }

        yield {
            "type": "sources",
            "content": []
        }

        return

    prompt = build_rag_prompt(
        question=question,
        retrieved_chunks=chunks,
        chat_history=chat_history
    )

    for token in manager.stream(
        prompt=prompt,
        system_prompt=SYSTEM_PROMPT
    ):

        yield {
            "type": "token",
            "content": token
        }

    yield {
        "type": "sources",
        "content": build_citations(chunks)
    }