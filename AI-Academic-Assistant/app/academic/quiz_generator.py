import json
import re

from sqlalchemy.orm import Session

from app.services.study_service import generate_academic_content


QUIZ_SYSTEM_PROMPT = """
You are an academic examination question generator.

Generate accurate multiple-choice questions from the supplied
academic material.

Return ONLY valid JSON with this structure:

{
  "questions": [
    {
      "question": "Question text",
      "options": {
        "A": "Option A",
        "B": "Option B",
        "C": "Option C",
        "D": "Option D"
      },
      "correct_answer": "A",
      "explanation": "Explanation"
    }
  ]
}

Rules:
- Exactly four options per question.
- Only one correct answer.
- Do not invent information outside the source.
- Avoid duplicate questions.
- Explanations must be educational.
- Return valid JSON without Markdown fences.
"""


def extract_json(text: str) -> dict:

    # Remove <think>...</think> blocks from reasoning models.
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)

    # Remove Markdown fences.
    text = re.sub(r"```(?:json)?", "", text, flags=re.IGNORECASE)

    # Keep only the outermost JSON object.
    start = text.find("{")
    end = text.rfind("}")

    if start == -1 or end == -1 or end <= start:
        raise ValueError("The model did not return JSON.")

    try:
        result = json.loads(text[start:end + 1])

    except json.JSONDecodeError as exc:
        raise ValueError(
            "The model returned invalid JSON. Please try again."
        ) from exc

    if not isinstance(result, dict):
        raise ValueError("Invalid response format.")

    return result


def validate_quiz(data: dict) -> dict:

    questions = data.get("questions")

    if not isinstance(questions, list) or not questions:
        raise ValueError("No quiz questions were generated.")

    for question in questions:

        if not isinstance(question, dict):
            raise ValueError("Invalid question format.")

        options = question.get("options")

        if not isinstance(options, dict):
            raise ValueError("Invalid options format.")

        if set(options.keys()) != {"A", "B", "C", "D"}:
            raise ValueError("Each question needs four options.")

        answer = question.get("correct_answer")

        if answer not in options:
            raise ValueError("Invalid correct answer.")

        if not question.get("question"):
            raise ValueError("Question text is missing.")

        if not question.get("explanation"):
            raise ValueError("Question explanation is missing.")

    return data


def generate_quiz(
    db: Session,
    document_text: str,
    number_of_questions: int = 5,
    difficulty: str = "medium"
) -> dict:

    if not document_text.strip():
        raise ValueError("Document content is empty.")

    if not 1 <= number_of_questions <= 20:
        raise ValueError("Choose between 1 and 20 questions.")

    if difficulty not in ("easy", "medium", "hard"):
        raise ValueError("Invalid difficulty.")

    prompt = f"""
Generate exactly {number_of_questions} MCQs.

Difficulty: {difficulty}

SOURCE MATERIAL:

{document_text[:30000]}

Generate questions covering different important concepts.
"""

    response = generate_academic_content(
        db=db,
        prompt=prompt,
        system_prompt=QUIZ_SYSTEM_PROMPT
    )

    result = extract_json(response)

    result["questions"] = result["questions"][:number_of_questions]

    if not result["questions"]:
        raise ValueError("No quiz questions were generated.")

    return result
    