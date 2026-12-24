def generate_citation(
    title: str,
    authors: list[str],
    year: str,
    publisher: str = "",
    journal: str = "",
    volume: str = "",
    issue: str = "",
    pages: str = "",
    doi: str = "",
    citation_style: str = "APA"
) -> str:

    if not title.strip():
        raise ValueError("Title is required.")

    if not authors:
        raise ValueError("At least one author is required.")

    if citation_style not in ("APA", "IEEE", "MLA"):
        raise ValueError("Unsupported citation style.")

    author_text = ", ".join(
        author.strip()
        for author in authors
        if author.strip()
    )

    if not author_text:
        raise ValueError("Valid author names are required.")

    doi_text = f"https://doi.org/{doi}" if doi else ""

    if citation_style == "APA":

        citation = f"{author_text} ({year}). {title}."

        if journal:
            citation += f" *{journal}*"

        if volume:
            citation += f", *{volume}*"

        if issue:
            citation += f"({issue})"

        if pages:
            citation += f", {pages}"

        if publisher:
            citation += f". {publisher}"

        if doi_text:
            citation += f". {doi_text}"

        return citation

    if citation_style == "IEEE":

        citation = f'{author_text}, "{title},"'

        if journal:
            citation += f" *{journal}*"

        if volume:
            citation += f", vol. {volume}"

        if issue:
            citation += f", no. {issue}"

        if pages:
            citation += f", pp. {pages}"

        citation += f", {year}."

        if doi_text:
            citation += f" doi: {doi_text}"

        return citation

    # MLA
    citation = f'{author_text}. "{title}."'

    if journal:
        citation += f" *{journal}*"

    if volume:
        citation += f", vol. {volume}"

    if issue:
        citation += f", no. {issue}"

    if pages:
        citation += f", pp. {pages}"

    citation += f", {year}."

    if publisher:
        citation += f" {publisher}."

    if doi_text:
        citation += f" {doi_text}"

    return citation