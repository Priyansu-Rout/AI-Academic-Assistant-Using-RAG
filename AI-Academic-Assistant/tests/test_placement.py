from app.database.models import (
    Base,
    DSAProblem,
    AptitudeAttempt,
    PlacementTodo
)

from app.placement.aptitude_service import calculate_accuracy


def test_aptitude_accuracy():

    attempts = [
        type("Attempt", (), {
            "total_questions": 20,
            "correct_answers": 15
        })(),
        type("Attempt", (), {
            "total_questions": 10,
            "correct_answers": 8
        })()
    ]

    assert calculate_accuracy(attempts) == 76.67


def test_empty_aptitude_accuracy():

    assert calculate_accuracy([]) == 0.0


def test_placement_models_exist():

    assert DSAProblem.__tablename__ == "dsa_problems"

    assert AptitudeAttempt.__tablename__ == "aptitude_attempts"

    assert PlacementTodo.__tablename__ == "placement_todos"