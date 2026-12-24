from sqlalchemy.orm import Session

from app.rag.loader import load_pdf

from app.services.study_service import (
    generate_academic_content
)


SUMMARY_SYSTEM_PROMPT = """
You are an academic document summarization assistant.

Summarize academic material accurately.

Rules:
1. Preserve important definitions and concepts.
2. Preserve technical terminology.
3. Do not invent information.
4. Highlight important formulas and facts.
5. Organize the output using Markdown headings.
6. Include key takeaways at the end.
7. Mention when the source does not provide enough information.
"""


def summarize_document(
    db: Session,
    file_path: str,
    summary_type: str = "detailed"
) -> str:

    pages = load_pdf(file_path)

    document_text = "\n\n".join(
        f"Page {page['page_number']}:\n{page['text']}"
        for page in pages
    )

    # Avoid passing an extremely large document in one prompt.
    if len(document_text) > 50000:
        raise ValueError(
            "Document is too large for this initial summarizer. "
            "Use chapter-wise or section-wise summarization."
        )

    instructions = {
        "short": (
            "Write a concise summary in approximately "
            "200-300 words."
        ),
        "detailed": (
            "Write a detailed summary with headings, "
            "explanations and key concepts."
        ),
        "exam": (
            "Create exam-oriented notes with definitions, "
            "important points, formulas and likely exam topics."
        )
    }

    if summary_type not in instructions:
        raise ValueError("Invalid summary type.")

    prompt = f"""
Summarization style:
{instructions[summary_type]}

DOCUMENT CONTENT:

{document_text}

Generate the summary.
"""

    return generate_academic_content(
        db=db,
        prompt=prompt,
        system_prompt=SUMMARY_SYSTEM_PROMPT
    )