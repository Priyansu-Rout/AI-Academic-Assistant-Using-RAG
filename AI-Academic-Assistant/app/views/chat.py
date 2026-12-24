import streamlit as st

from app.database.connection import SessionLocal

from app.database.repository import (
    list_conversations,
    list_documents,
    get_messages
)

from app.services.chat_service import (
    create_new_chat,
    send_message_stream
)


def render_sources(sources):

    if not sources:
        return

    with st.expander("📚 View source citations"):

        for source in sources:

            st.markdown(
                f"**[{source['source_id']}] "
                f"{source['document_name']}**"
            )

            st.caption(
                f"PDF page: {source['page_number']}"
            )


def render():

    st.title("💬 Academic Chat")

    # Initialize session state.
    if "conversation_id" not in st.session_state:
        st.session_state.conversation_id = None

    with st.sidebar:

        st.subheader("Conversations")

        if st.button(
            "＋ New Chat",
            use_container_width=True
        ):

            with SessionLocal() as db:

                conversation = create_new_chat(db)

                st.session_state.conversation_id = conversation.id

            st.rerun()

        with SessionLocal() as db:
            conversations = list_conversations(db)

        for conversation in conversations:

            if st.button(
                conversation.title,
                key=f"conversation_{conversation.id}",
                use_container_width=True
            ):

                st.session_state.conversation_id = conversation.id

                st.rerun()

    # Load available documents.
    with SessionLocal() as db:
        documents = list_documents(db)

    completed_documents = [
        document
        for document in documents
        if document.status == "completed"
    ]

    if not completed_documents:

        st.warning(
            "Upload and process at least one PDF "
            "before starting document chat."
        )

        return

    document_options = {
        "All documents": None
    }

    for document in completed_documents:

        document_options[
            document.original_name
        ] = document.id

    selected_document = st.selectbox(
        "Search in",
        list(document_options.keys())
    )

    selected_document_ids = document_options[
        selected_document
    ]

    document_ids = (
        [selected_document_ids]
        if selected_document_ids
        else None
    )

    # Create first conversation automatically.
    if not st.session_state.conversation_id:

        st.info("Create a new chat to begin.")

        return

    conversation_id = st.session_state.conversation_id

    # Load existing messages.
    with SessionLocal() as db:

        messages = get_messages(
            db,
            conversation_id
        )

        messages_data = [
            {
                "role": message.role,
                "content": message.content,
                "sources": message.sources or []
            }
            for message in messages
        ]

    # Display conversation.
    for message in messages_data:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

            if message["role"] == "assistant":
                render_sources(message["sources"])

    # New question.
    question = st.chat_input(
        "Ask something about your academic documents..."
    )

    if question:

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            response_placeholder = st.empty()

            answer = ""
            sources = []

            try:

                with SessionLocal() as db:

                    events = send_message_stream(
                        db=db,
                        conversation_id=conversation_id,
                        question=question,
                        document_ids=document_ids
                    )

                    for event in events:

                        if event["type"] in ("token", "answer"):

                            answer += event["content"]

                            response_placeholder.markdown(
                                answer + "▌"
                            )

                        elif event["type"] == "sources":

                            sources = event["content"]

                response_placeholder.markdown(answer)

                render_sources(sources)
                st.rerun()

            except Exception as exc:

                st.error(
                    f"Unable to generate response: {exc}"
                )
                st.caption(
                    "Check your active provider and document index."
                )
