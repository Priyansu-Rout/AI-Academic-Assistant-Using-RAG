
import streamlit as st
from sqlalchemy import func

from app.database.connection import SessionLocal
from app.database.models import (
    Document,
    Conversation,
    DSAProblem,
    AptitudeAttempt,
    PlacementTodo,
)
from app.rag.vector_store import get_vector_count


def get_dashboard_stats(db):

    total_documents = db.query(Document).count()

    total_conversations = db.query(Conversation).count()

    solved_problems = (
        db.query(DSAProblem)
        .filter(DSAProblem.status == "Solved")
        .count()
    )

    total_dsa_problems = db.query(DSAProblem).count()

    total_attempts = db.query(
        func.coalesce(func.sum(AptitudeAttempt.total_questions), 0)
    ).scalar()

    correct_answers = db.query(
        func.coalesce(func.sum(AptitudeAttempt.correct_answers), 0)
    ).scalar()

    aptitude_accuracy = (
        (correct_answers / total_attempts) * 100
        if total_attempts
        else 0
    )

    pending_tasks = (
        db.query(PlacementTodo)
        .filter(PlacementTodo.is_completed == False)
        .count()
    )

    return {
        "documents": total_documents,
        "conversations": total_conversations,
        "solved_dsa": solved_problems,
        "total_dsa": total_dsa_problems,
        "aptitude_accuracy": aptitude_accuracy,
        "pending_tasks": pending_tasks,
    }


def render():

    st.title("🎓 AI Academic Assistant")
    st.caption("Your personal academic learning dashboard")

    with SessionLocal() as db:

        try:
            stats = get_dashboard_stats(db)

            try:
                vector_count = get_vector_count()
            except Exception:
                vector_count = 0

            # Main statistics
            st.subheader("Academic Overview")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Uploaded Documents",
                stats["documents"],
            )

            col2.metric(
                "Indexed Chunks",
                vector_count,
            )

            col3.metric(
                "Conversations",
                stats["conversations"],
            )

            st.divider()

            # Placement statistics
            st.subheader("Placement Preparation")

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "DSA Problems Solved",
                f'{stats["solved_dsa"]}/{stats["total_dsa"]}',
            )

            col2.metric(
                "Aptitude Accuracy",
                f'{stats["aptitude_accuracy"]:.1f}%',
            )

            col3.metric(
                "Pending Tasks",
                stats["pending_tasks"],
            )

            # DSA progress
            st.divider()
            st.subheader("DSA Progress")

            if stats["total_dsa"] > 0:

                progress = (
                    stats["solved_dsa"] / stats["total_dsa"]
                )

                st.progress(progress)

                st.caption(
                    f'{stats["solved_dsa"]} out of '
                    f'{stats["total_dsa"]} problems completed'
                )

            else:
                st.info("Start adding DSA problems to track your progress.")

            # Recent documents
            st.divider()
            st.subheader("Recently Uploaded Documents")

            recent_documents = (
                db.query(Document)
                .order_by(Document.uploaded_at.desc())
                .limit(5)
                .all()
            )

            if recent_documents:

                for document in recent_documents:

                    st.markdown(
                        f"📄 **{document.original_name}**"
                    )

                    st.caption(
                        f"Status: {document.status}"
                    )

            else:
                st.info("No documents uploaded yet.")

        except Exception as error:
            st.error("Unable to load dashboard statistics.")
            st.exception(error)
