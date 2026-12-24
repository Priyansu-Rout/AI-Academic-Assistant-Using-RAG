from sqlalchemy.orm import Session

from app.database.models import AptitudeAttempt


def save_attempt(
    db: Session,
    topic: str,
    total_questions: int,
    correct_answers: int,
    time_taken_minutes: int
):

    if total_questions <= 0:
        raise ValueError("Total questions must be positive.")

    if not 0 <= correct_answers <= total_questions:
        raise ValueError("Invalid correct answer count.")

    if time_taken_minutes < 0:
        raise ValueError("Time cannot be negative.")

    attempt = AptitudeAttempt(
        topic=topic,
        total_questions=total_questions,
        correct_answers=correct_answers,
        time_taken_minutes=time_taken_minutes
    )

    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return attempt


def get_attempts(db: Session):

    return (
        db.query(AptitudeAttempt)
        .order_by(AptitudeAttempt.created_at.desc())
        .all()
    )


def calculate_accuracy(attempts):

    total_questions = sum(
        item.total_questions for item in attempts
    )

    correct_answers = sum(
        item.correct_answers for item in attempts
    )

    if total_questions == 0:
        return 0.0

    return round(
        correct_answers / total_questions * 100,
        2
    )