import streamlit as st

from app.database.connection import SessionLocal

from app.placement.dsa_service import (
    add_problem,
    get_problems,
    update_problem_status,
    delete_problem
)

from app.placement.aptitude_service import (
    save_attempt,
    get_attempts,
    calculate_accuracy
)

from app.placement.todo_service import (
    add_todo,
    get_todos,
    toggle_todo,
    delete_todo
)


def render():

    st.title("🎯 Placement Preparation")

    st.write(
        "Track your DSA practice, aptitude performance "
        "and daily preparation tasks."
    )

    tab1, tab2, tab3 = st.tabs([
        "DSA Tracker",
        "Aptitude",
        "Daily Tasks"
    ])

    # DSA TRACKER
    with tab1:

        st.subheader("DSA Problem Tracker")

        with st.form("add_dsa_problem"):

            title = st.text_input("Problem title")

            topic = st.selectbox(
                "Topic",
                [
                    "Arrays",
                    "Strings",
                    "Linked Lists",
                    "Stacks",
                    "Queues",
                    "Trees",
                    "Graphs",
                    "Dynamic Programming",
                    "Sorting",
                    "Searching",
                    "Hashing",
                    "Other"
                ]
            )

            difficulty = st.selectbox(
                "Difficulty",
                ["Easy", "Medium", "Hard"]
            )

            platform = st.selectbox(
                "Platform",
                ["LeetCode", "GeeksforGeeks", "HackerRank", "Other"]
            )

            url = st.text_input("Problem URL (optional)")

            submitted = st.form_submit_button(
                "Add Problem",
                type="primary"
            )

            if submitted:

                try:

                    with SessionLocal() as db:

                        add_problem(
                            db=db,
                            title=title,
                            topic=topic,
                            difficulty=difficulty,
                            platform=platform,
                            problem_url=url
                        )

                    st.success("Problem added.")
                    st.rerun()

                except Exception as exc:

                    st.error(str(exc))

        with SessionLocal() as db:

            problems = get_problems(db)

            total = len(problems)

            solved = sum(
                p.status == "Solved" for p in problems
            )

            progress = (
                solved / total * 100
                if total else 0
            )

            col1, col2, col3 = st.columns(3)

            col1.metric("Total", total)
            col2.metric("Solved", solved)
            col3.metric("Progress", f"{progress:.1f}%")

            st.progress(progress / 100)

            for problem in problems:

                with st.container(border=True):

                    st.markdown(
                        f"**{problem.title}**"
                    )

                    st.caption(
                        f"{problem.topic} | "
                        f"{problem.difficulty} | "
                        f"{problem.platform}"
                    )

                    if problem.problem_url:

                        st.markdown(
                            f"[Open Problem]({problem.problem_url})"
                        )

                    new_status = st.selectbox(
                        "Status",
                        [
                            "Not Started",
                            "In Progress",
                            "Solved"
                        ],
                        index=[
                            "Not Started",
                            "In Progress",
                            "Solved"
                        ].index(problem.status),
                        key=f"dsa_status_{problem.id}"
                    )

                    if new_status != problem.status:

                        update_problem_status(
                            db,
                            problem.id,
                            new_status
                        )

                        st.rerun()

                    if st.button(
                        "Delete Problem",
                        key=f"delete_problem_{problem.id}"
                    ):

                        delete_problem(db, problem.id)
                        st.rerun()

    # APTITUDE TRACKER
    with tab2:

        st.subheader("Aptitude Performance")

        with st.form("aptitude_form"):

            topic = st.selectbox(
                "Aptitude Topic",
                [
                    "Quantitative Aptitude",
                    "Logical Reasoning",
                    "Verbal Ability",
                    "Data Interpretation",
                    "Probability",
                    "Other"
                ]
            )

            total_questions = st.number_input(
                "Total questions",
                min_value=1,
                value=20
            )

            correct_answers = st.number_input(
                "Correct answers",
                min_value=0,
                value=15
            )

            time_taken = st.number_input(
                "Time taken (minutes)",
                min_value=0,
                value=30
            )

            submitted = st.form_submit_button(
                "Save Attempt",
                type="primary"
            )

            if submitted:

                try:

                    with SessionLocal() as db:

                        save_attempt(
                            db=db,
                            topic=topic,
                            total_questions=total_questions,
                            correct_answers=correct_answers,
                            time_taken_minutes=time_taken
                        )

                    st.success("Attempt saved.")
                    st.rerun()

                except Exception as exc:

                    st.error(str(exc))

        with SessionLocal() as db:

            attempts = get_attempts(db)

            accuracy = calculate_accuracy(attempts)

            st.metric(
                "Overall Accuracy",
                f"{accuracy:.2f}%"
            )

            st.metric(
                "Practice Sessions",
                len(attempts)
            )

            if attempts:

                chart_data = [
                    {
                        "Topic": item.topic,
                        "Accuracy": (
                            item.correct_answers
                            / item.total_questions * 100
                        )
                    }
                    for item in reversed(attempts)
                ]

                st.bar_chart(
                    chart_data,
                    x="Topic",
                    y="Accuracy"
                )

                st.subheader("Recent Attempts")

                for attempt in attempts:

                    st.write(
                        f"**{attempt.topic}** — "
                        f"{attempt.correct_answers}/"
                        f"{attempt.total_questions} correct"
                    )

    # DAILY TASKS
    with tab3:

        st.subheader("Daily Preparation Tasks")

        with st.form("add_todo_form"):

            title = st.text_input("Task")

            category = st.selectbox(
                "Category",
                [
                    "DSA",
                    "Aptitude",
                    "Machine Learning",
                    "Core CS",
                    "Interview Preparation",
                    "Project",
                    "Other"
                ]
            )

            submitted = st.form_submit_button(
                "Add Task",
                type="primary"
            )

            if submitted:

                try:

                    with SessionLocal() as db:

                        add_todo(
                            db=db,
                            title=title,
                            category=category
                        )

                    st.success("Task added.")
                    st.rerun()

                except Exception as exc:

                    st.error(str(exc))

        with SessionLocal() as db:

            todos = get_todos(db)

            completed = sum(
                todo.is_completed for todo in todos
            )

            total = len(todos)

            st.metric(
                "Tasks completed",
                f"{completed}/{total}"
            )

            for todo in todos:

                col1, col2 = st.columns([5, 1])

                with col1:

                    checked = st.checkbox(
                        f"{todo.title} ({todo.category})",
                        value=todo.is_completed,
                        key=f"todo_{todo.id}"
                    )

                    if checked != todo.is_completed:

                        toggle_todo(db, todo.id)
                        st.rerun()

                with col2:

                    if st.button(
                        "Delete",
                        key=f"delete_todo_{todo.id}"
                    ):

                        delete_todo(db, todo.id)
                        st.rerun()