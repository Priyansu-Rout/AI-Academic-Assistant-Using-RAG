from datetime import datetime

from sqlalchemy.orm import Session

from app.database.models import PlacementTodo


def add_todo(
    db: Session,
    title: str,
    category: str = "General"
):

    if not title.strip():
        raise ValueError("Task title is required.")

    todo = PlacementTodo(
        title=title.strip(),
        category=category
    )

    db.add(todo)
    db.commit()
    db.refresh(todo)

    return todo


def get_todos(db: Session):

    return (
        db.query(PlacementTodo)
        .order_by(PlacementTodo.created_at.desc())
        .all()
    )


def toggle_todo(
    db: Session,
    todo_id: str
):

    todo = db.get(PlacementTodo, todo_id)

    if not todo:
        raise ValueError("Task not found.")

    todo.is_completed = not todo.is_completed

    db.commit()

    return todo


def delete_todo(
    db: Session,
    todo_id: str
):

    todo = db.get(PlacementTodo, todo_id)

    if not todo:
        return False

    db.delete(todo)
    db.commit()

    return True