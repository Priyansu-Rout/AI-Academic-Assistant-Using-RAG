import json

from sqlalchemy.orm import Session

from app.services.study_service import generate_academic_content

from app.academic.quiz_generator import extract_json


FLASHCARD_SYSTEM_PROMPT = """
You are an academic flashcard generator.

Create useful question-answer flashcards from the supplied content.

Return only valid JSON:

{
  "flashcards": [
    {
      "question": "What is machine learning?",
      "answer": "Machine learning is..."
    }
  ]
}

Rules:
1. Questions should be clear and concise.
2. Answers should be accurate and understandable.
3. Cover important concepts and definitions.
4. Include formulas when relevant.
5. Avoid duplicate cards.
6. Do not invent information.
7. Return valid JSON only.
"""


def generate_flashcards(
    db: Session,
    document_text: str,
    number_of_cards: int = 10
) -> dict:

    if not document_text.strip():
        raise ValueError("Document content is empty.")

    if not 1 <= number_of_cards <= 30:
        raise ValueError("Choose between 1 and 30 flashcards.")

    prompt = f"""
Generate exactly {number_of_cards} flashcards.

SOURCE MATERIAL:

{document_text[:30000]}
"""

    response = generate_academic_content(
        db=db,
        prompt=prompt,
        system_prompt=FLASHCARD_SYSTEM_PROMPT
    )

    result = extract_json(response)

    cards = result.get("flashcards")

    if not isinstance(cards, list) or not cards:
        raise ValueError("No flashcards were generated.")

    for card in cards:

        if not card.get("question") or not card.get("answer"):
            raise ValueError("Invalid flashcard.")

    result["flashcards"] = cards[:number_of_cards]

    return result