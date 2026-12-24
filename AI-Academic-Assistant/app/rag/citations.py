def build_citations(
    retrieved_chunks: list[dict]
) -> list[dict]:

    citations = []

    for index, chunk in enumerate(
        retrieved_chunks,
        start=1
    ):

        citations.append({
            "source_id": f"S{index}",
            "document_id": chunk.get("document_id"),
            "document_name": chunk.get("document_name"),
            "page_number": chunk.get("page_number"),
            "score": chunk.get("score")
        })

    return citations


def format_citations(
    citations: list[dict]
) -> str:

    if not citations:
        return "No sources found."

    lines = []

    for citation in citations:

        lines.append(
            f"[{citation['source_id']}] "
            f"{citation['document_name']} "
            f"(Page {citation['page_number']})"
        )

    return "\n".join(lines)

