import streamlit as st

from app.database.connection import SessionLocal
from app.database.repository import list_documents

from app.rag.loader import load_pdf

from app.academic.summarizer import summarize_document
from app.academic.quiz_generator import generate_quiz
from app.academic.flashcard_generator import generate_flashcards
from app.academic.paper_analyzer import analyze_research_paper
from app.academic.citation_generator import generate_citation


def get_completed_documents():

    with SessionLocal() as db:
        documents = list_documents(db)

        return [
            {
                "id": doc.id,
                "name": doc.original_name,
                "path": doc.file_path
            }
            for doc in documents
            if doc.status == "completed"
        ]


def get_document_text(file_path):

    pages = load_pdf(file_path)

    return "\n\n".join(
        f"Page {page['page_number']}:\n{page['text']}"
        for page in pages
    )


def render():

    st.title("🎓 Academic Study Tools")

    st.write(
        "Summarize academic documents, create quizzes, "
        "generate flashcards and analyze research papers."
    )

    documents = get_completed_documents()

    if not documents:

        st.warning(
            "Upload and process a PDF before using these tools."
        )

        return

    document_names = [
        doc["name"] for doc in documents
    ]

    selected_name = st.selectbox(
        "Select an academic document",
        document_names
    )

    selected_document = next(
        doc for doc in documents
        if doc["name"] == selected_name
    )

    file_path = selected_document["path"]

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📝 Summarizer",
        "🧠 Quiz",
        "📚 Flashcards",
        "🔬 Paper Analyzer",
        "📖 Citations"
    ])

    # ----------------------------------
    # SUMMARIZER
    # ----------------------------------

    with tab1:

        st.subheader("Document Summarizer")

        summary_type = st.selectbox(
            "Summary type",
            ["short", "detailed", "exam"],
            format_func=lambda value: value.title()
        )

        if st.button(
            "Generate Summary",
            key="generate_summary",
            type="primary"
        ):

            try:

                with st.spinner("Summarizing document..."):

                    with SessionLocal() as db:

                        summary = summarize_document(
                            db=db,
                            file_path=file_path,
                            summary_type=summary_type
                        )

                st.session_state.study_summary = summary

            except Exception as exc:

                st.error(f"Summary failed: {exc}")

        if st.session_state.get("study_summary"):

            st.markdown(
                st.session_state.study_summary
            )

            st.download_button(
                "Download Summary",
                data=st.session_state.study_summary,
                file_name="academic_summary.md",
                mime="text/markdown"
            )

    # ----------------------------------
    # QUIZ
    # ----------------------------------

    with tab2:

        st.subheader("MCQ Quiz Generator")

        question_count = st.slider(
            "Number of questions",
            min_value=1,
            max_value=20,
            value=5
        )

        difficulty = st.selectbox(
            "Difficulty",
            ["easy", "medium", "hard"]
        )

        if st.button(
            "Generate Quiz",
            key="generate_quiz",
            type="primary"
        ):

            try:

                with st.spinner("Generating quiz..."):

                    text = get_document_text(file_path)

                    with SessionLocal() as db:

                        quiz = generate_quiz(
                            db=db,
                            document_text=text,
                            number_of_questions=question_count,
                            difficulty=difficulty
                        )

                st.session_state.generated_quiz = quiz

                st.session_state.quiz_submitted = False

                st.session_state.quiz_answers = {}

            except Exception as exc:

                st.error(f"Quiz generation failed: {exc}")

        quiz = st.session_state.get("generated_quiz")

        if quiz:

            st.markdown("### Your Quiz")

            with st.form("academic_quiz_form"):

                answers = {}

                for index, question in enumerate(
                    quiz["questions"]
                ):

                    st.markdown(
                        f"**Q{index + 1}. "
                        f"{question['question']}**"
                    )

                    options = question["options"]

                    answers[index] = st.radio(
                        "Choose an answer",
                        options=list(options.keys()),
                        format_func=lambda key, opts=options: (
                            f"{key}. {opts[key]}"
                        ),
                        key=f"quiz_answer_{index}"
                    )

                    st.divider()

                submitted = st.form_submit_button(
                    "Submit Quiz",
                    type="primary"
                )

            if submitted:

                st.session_state.quiz_answers = answers

                st.session_state.quiz_submitted = True

            if st.session_state.get("quiz_submitted"):

                correct_count = 0

                for index, question in enumerate(
                    quiz["questions"]
                ):

                    selected = st.session_state.quiz_answers.get(
                        index
                    )

                    correct = question["correct_answer"]

                    if selected == correct:
                        correct_count += 1

                total = len(quiz["questions"])

                st.success(
                    f"Your score: {correct_count}/{total}"
                )

                for index, question in enumerate(
                    quiz["questions"]
                ):

                    selected = st.session_state.quiz_answers.get(
                        index
                    )

                    correct = question["correct_answer"]

                    st.markdown(
                        f"**Question {index + 1}**"
                    )

                    if selected == correct:
                        st.success("Correct answer!")
                    else:
                        st.error(
                            f"Your answer: {selected}. "
                            f"Correct answer: {correct}."
                        )

                    st.info(
                        question["explanation"]
                    )

    # ----------------------------------
    # FLASHCARDS
    # ----------------------------------

    with tab3:

        st.subheader("Flashcard Generator")

        card_count = st.slider(
            "Number of flashcards",
            min_value=1,
            max_value=30,
            value=10
        )

        if st.button(
            "Generate Flashcards",
            key="generate_flashcards",
            type="primary"
        ):

            try:

                with st.spinner("Creating flashcards..."):

                    text = get_document_text(file_path)

                    with SessionLocal() as db:

                        result = generate_flashcards(
                            db=db,
                            document_text=text,
                            number_of_cards=card_count
                        )

                st.session_state.flashcards = result[
                    "flashcards"
                ]

                st.session_state.flashcard_index = 0

                st.session_state.show_flashcard_answer = False

            except Exception as exc:

                st.error(f"Flashcard generation failed: {exc}")

        cards = st.session_state.get("flashcards", [])

        if cards:

            index = st.session_state.flashcard_index

            card = cards[index]

            st.caption(
                f"Card {index + 1} of {len(cards)}"
            )

            st.progress(
                (index + 1) / len(cards)
            )

            with st.container(border=True):

                st.markdown("### Question")

                st.markdown(card["question"])

                if st.button(
                    "Show Answer",
                    key="btn_show_flashcard_answer"
                ):

                    st.session_state.show_flashcard_answer = True

                if st.session_state.get("show_flashcard_answer", False):

                    st.divider()

                    st.markdown("### Answer")

                    st.markdown(card["answer"])

            col1, col2 = st.columns(2)

            with col1:

                if st.button(
                    "Previous",
                    disabled=index == 0,
                    use_container_width=True
                ):

                    st.session_state.flashcard_index -= 1

                    st.session_state.show_flashcard_answer = False

                    st.rerun()

            with col2:

                if st.button(
                    "Next",
                    disabled=index == len(cards) - 1,
                    use_container_width=True
                ):

                    st.session_state.flashcard_index += 1

                    st.session_state.show_flashcard_answer = False

                    st.rerun()

    # ----------------------------------
    # RESEARCH PAPER ANALYZER
    # ----------------------------------

    with tab4:

        st.subheader("Research Paper Analyzer")

        st.write(
            "Extract the research problem, objectives, "
            "methodology, results and research gaps."
        )

        if st.button(
            "Analyze Research Paper",
            key="analyze_paper",
            type="primary"
        ):

            try:

                with st.spinner("Analyzing research paper..."):

                    with SessionLocal() as db:

                        analysis = analyze_research_paper(
                            db=db,
                            file_path=file_path
                        )

                st.session_state.paper_analysis = analysis

            except Exception as exc:

                st.error(f"Paper analysis failed: {exc}")

        if st.session_state.get("paper_analysis"):

            st.markdown(
                st.session_state.paper_analysis
            )

            st.download_button(
                "Download Analysis",
                data=st.session_state.paper_analysis,
                file_name="research_paper_analysis.md",
                mime="text/markdown"
            )

    # ----------------------------------
    # CITATION GENERATOR
    # ----------------------------------

    with tab5:

        st.subheader("Citation Generator")

        title = st.text_input(
            "Paper or book title"
        )

        authors_text = st.text_area(
            "Authors (one author per line)",
            placeholder="Author One\nAuthor Two"
        )

        year = st.text_input(
            "Publication year",
            placeholder="2025"
        )

        journal = st.text_input(
            "Journal or conference name"
        )

        publisher = st.text_input(
            "Publisher"
        )

        volume = st.text_input("Volume")

        issue = st.text_input("Issue")

        pages = st.text_input("Page range")

        doi = st.text_input("DOI (optional)")

        citation_style = st.selectbox(
            "Citation style",
            ["APA", "IEEE", "MLA"]
        )

        if st.button(
            "Generate Citation",
            type="primary",
            key="generate_citation"
        ):

            try:

                authors = [
                    author.strip()
                    for author in authors_text.splitlines()
                    if author.strip()
                ]

                citation = generate_citation(
                    title=title,
                    authors=authors,
                    year=year,
                    publisher=publisher,
                    journal=journal,
                    volume=volume,
                    issue=issue,
                    pages=pages,
                    doi=doi,
                    citation_style=citation_style
                )

                st.session_state.generated_citation = citation

            except Exception as exc:

                st.error(f"Citation generation failed: {exc}")

        if st.session_state.get("generated_citation"):

            st.markdown("### Generated Citation")

            st.code(
                st.session_state.generated_citation,
                language=None
            )

            st.download_button(
                "Download Citation",
                data=st.session_state.generated_citation,
                file_name="citation.txt",
                mime="text/plain"
            )