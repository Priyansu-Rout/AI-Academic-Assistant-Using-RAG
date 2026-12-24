from app.rag.citations import (
    build_citations,
    format_citations
)

from app.rag.prompt_builder import build_rag_prompt


def sample_chunks():

    return [
        {
            "document_id": "doc-1",
            "document_name": "Machine Learning.pdf",
            "page_number": 5,
            "chunk_index": 0,
            "text": "Machine learning is a subset of AI.",
            "score": 0.92
        },
        {
            "document_id": "doc-1",
            "document_name": "Machine Learning.pdf",
            "page_number": 6,
            "chunk_index": 1,
            "text": "Supervised learning uses labelled data.",
            "score": 0.88
        }
    ]


def test_build_citations():

    citations = build_citations(sample_chunks())

    assert len(citations) == 2

    assert citations[0]["source_id"] == "S1"

    assert citations[0]["page_number"] == 5

    assert citations[1]["source_id"] == "S2"

    assert citations[1]["page_number"] == 6


def test_format_citations():

    citations = build_citations(sample_chunks())

    result = format_citations(citations)

    assert "[S1]" in result

    assert "Machine Learning.pdf" in result

    assert "Page 5" in result


def test_prompt_contains_document_context():

    prompt = build_rag_prompt(
        question="What is machine learning?",
        retrieved_chunks=sample_chunks()
    )

    assert "What is machine learning?" in prompt

    assert "Machine learning is a subset of AI." in prompt

    assert "[S1]" in prompt

    assert "Page: 5" in prompt


def test_prompt_contains_chat_history():

    prompt = build_rag_prompt(
        question="Explain it with an example.",
        retrieved_chunks=sample_chunks(),
        chat_history=[
            {
                "role": "user",
                "content": "What is supervised learning?"
            },
            {
                "role": "assistant",
                "content": "It learns from labelled examples."
            }
        ]
    )

    assert "What is supervised learning?" in prompt

    assert "Explain it with an example." in prompt


def test_empty_citations():

    result = format_citations([])

    assert result == "No sources found."