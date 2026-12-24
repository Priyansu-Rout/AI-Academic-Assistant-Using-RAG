from sqlalchemy.orm import Session

from app.rag.loader import load_pdf

from app.services.study_service import generate_academic_content


PAPER_ANALYSIS_PROMPT = """
You are an academic research paper analysis assistant.

Analyze the supplied research paper.

Use these sections:

1. Research title
2. Abstract summary
3. Research problem
4. Research objectives
5. Research gap
6. Proposed methodology
7. Dataset and data collection
8. Algorithms or technologies used
9. Experimental results
10. Key findings
11. Limitations
12. Future research directions
13. Important keywords

Rules:
- Base your analysis on the supplied paper.
- Never invent experimental results or datasets.
- Mark unavailable information as "Not clearly specified".
- Clearly distinguish the paper's claims from your interpretation.
- Use professional academic language.
- Do not claim a research gap is novel without evidence.
"""


def analyze_research_paper(
    db: Session,
    file_path: str
) -> str:

    pages = load_pdf(file_path)

    paper_text = "\n\n".join(
        f"Page {page['page_number']}:\n{page['text']}"
        for page in pages
    )

    if len(paper_text) > 50000:
        raise ValueError(
            "Paper is too large for this initial analyzer. "
            "Use section-wise analysis for longer papers."
        )

    prompt = f"""
Analyze this research paper.

PAPER CONTENT:

{paper_text}
"""

    return generate_academic_content(
        db=db,
        prompt=prompt,
        system_prompt=PAPER_ANALYSIS_PROMPT
    )