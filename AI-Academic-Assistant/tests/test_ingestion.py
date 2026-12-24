from app.rag.loader import clean_page_text
from app.rag.splitter import split_pages


def test_clean_page_text():

    text = """
    Artificial Intelligence

    Machine   Learning   is   important.
    """

    result = clean_page_text(text)

    assert result == (
        "Artificial Intelligence\n"
        "Machine Learning is important."
    )


def test_split_pages_preserves_page_numbers():

    pages = [
        {
            "page_number": 1,
            "text": "Artificial Intelligence " * 100
        },
        {
            "page_number": 2,
            "text": "Machine Learning " * 100
        }
    ]

    chunks = split_pages(pages)

    assert len(chunks) > 1

    assert all(
        chunk["page_number"] in [1, 2]
        for chunk in chunks
    )

    assert any(
        chunk["page_number"] == 1
        for chunk in chunks
    )

    assert any(
        chunk["page_number"] == 2
        for chunk in chunks
    )


def test_chunks_are_not_empty():

    pages = [
        {
            "page_number": 1,
            "text": "This is a sample academic document."
        }
    ]

    chunks = split_pages(pages)

    assert len(chunks) > 0

    assert all(
        chunk["text"].strip()
        for chunk in chunks
    )