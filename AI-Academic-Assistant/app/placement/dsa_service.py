from datetime import datetime

from sqlalchemy.orm import Session

from app.database.models import DSAProblem


def add_problem(
    db: Session,
    title: str,
    topic: str,
    difficulty: str,
    platform: str = "Other",
    problem_url: str = ""
):

    if not title.strip():
        raise ValueError("Problem title is required.")

    if difficulty not in ("Easy", "Medium", "Hard"):
        raise ValueError("Invalid difficulty.")

    problem = DSAProblem(
        title=title.strip(),
        topic=topic,
        difficulty=difficulty,
        platform=platform,
        problem_url=problem_url or None,
        status="Not Started"
    )

    db.add(problem)
    db.commit()
    db.refresh(problem)

    return problem


def update_problem_status(
    db: Session,
    problem_id: str,
    status: str
):

    if status not in (
        "Not Started",
        "In Progress",
        "Solved"
    ):
        raise ValueError("Invalid status.")

    problem = db.get(DSAProblem, problem_id)

    if not problem:
        raise ValueError("Problem not found.")

    problem.status = status

    if status == "Solved":
        problem.solved_at = datetime.utcnow()
    else:
        problem.solved_at = None

    db.commit()

    return problem


def get_problems(db: Session):

    return (
        db.query(DSAProblem)
        .order_by(DSAProblem.created_at.desc())
        .all()
    )


def delete_problem(db: Session, problem_id: str):

    problem = db.get(DSAProblem, problem_id)

    if not problem:
        return False

    db.delete(problem)
    db.commit()

    return True