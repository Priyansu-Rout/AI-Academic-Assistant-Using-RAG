from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings


def split_pages(pages: list[dict]) -> list[dict]:

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.CHUNK_SIZE,
        chunk_overlap=settings.CHUNK_OVERLAP,
        separators=[
            "\n\n",
            "\n",
            ". ",
            " ",
            ""
        ],
        add_start_index=True
    )

    chunks = []

    for page in pages:

        page_number = page["page_number"]
        page_text = page["text"]

        documents = splitter.create_documents(
            texts=[page_text],
            metadatas=[{"page_number": page_number}]
        )

        for document in documents:

            content = document.page_content.strip()

            if not content:
                continue

            chunks.append({
                "text": content,
                "page_number": page_number,
                "start_index": document.metadata.get(
                    "start_index", 0
                )
            })

    return chunks