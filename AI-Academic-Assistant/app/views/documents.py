from pathlib import Path

import streamlit as st

from app.config import DOCUMENT_DIR

from app.database.connection import SessionLocal

from app.database.repository import list_documents

from app.rag.vector_store import delete_document_vectors

from app.services.document_service import (
    process_uploaded_pdf,
    delete_document
)


def render():

    st.title("📚 Document Library")

    st.write(
        "Upload academic PDFs and build your searchable knowledge base."
    )

    st.divider()

    st.subheader("Upload PDF Documents")

    uploaded_files = st.file_uploader(
        "Choose PDF files",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:

        if st.button(
            "Upload and Process",
            type="primary"
        ):

            for uploaded_file in uploaded_files:

                with st.spinner(
                    f"Processing {uploaded_file.name}..."
                ):

                    try:

                        with SessionLocal() as db:

                            result = process_uploaded_pdf(
                                db,
                                uploaded_file
                            )

                        if result["success"]:

                            st.success(
                                f"{uploaded_file.name}: "
                                f"{result['total_pages']} pages, "
                                f"{result['total_chunks']} chunks."
                            )

                        else:

                            st.warning(
                                f"{uploaded_file.name}: "
                                f"{result['message']}"
                            )

                    except Exception as exc:

                        st.error(
                            f"{uploaded_file.name}: {exc}"
                        )

            
    st.divider()

    render_document_library()

    st.divider()

    st.subheader("Your Documents")

    with SessionLocal() as db:

        documents = list_documents(db)

        if not documents:

            st.info("No documents uploaded yet.")

        else:

            st.write(f"**Total documents:** {len(documents)}")

            for document in documents:

                with st.container(border=True):

                    col1, col2 = st.columns([4, 1])

                    with col1:

                        st.markdown(
                            f"**{document.original_name}**"
                        )

                        st.caption(
                            f"Status: {document.status}"
                        )

                        st.caption(
                            f"Pages: {document.total_pages} | "
                            f"Chunks: {document.total_chunks}"
                        )

                        st.caption(
                            f"Size: "
                            f"{document.file_size / (1024 * 1024):.2f} MB"
                        )

                        if document.error_message:
                            st.error(document.error_message)

                    with col2:

                        if st.button(
                            "Delete",
                            key=f"delete_{document.id}"
                        ):

                            try:

                                with SessionLocal() as delete_db:

                                    delete_document(
                                        delete_db,
                                        document.id
                                    )

                                st.success("Document deleted.")

                                st.rerun()

                            except Exception as exc:

                                st.error(
                                    f"Deletion failed: {exc}"
                                )


def render_document_library():

    st.subheader("📚 Document Library")

    with SessionLocal() as db:
        documents = list_documents(db)

        if not documents:
            st.info("No documents uploaded yet.")
            return

        search_query = st.text_input(
            "Search documents",
            placeholder="Enter document name...",
        )

        statuses = sorted({
            doc.status for doc in documents if doc.status
        })

        selected_status = st.selectbox(
            "Filter by status",
            ["All"] + statuses,
        )

        filtered_documents = documents

        if search_query:
            filtered_documents = [
                doc for doc in filtered_documents
                if search_query.lower() in doc.original_name.lower()
            ]

        if selected_status != "All":
            filtered_documents = [
                doc for doc in filtered_documents
                if doc.status == selected_status
            ]

        st.caption(
            f"Showing {len(filtered_documents)} of "
            f"{len(documents)} documents"
        )

        if not filtered_documents:
            st.info("No matching documents found.")
            return

        for document in filtered_documents:

            with st.container(border=True):

                col1, col2 = st.columns([4, 1])

                with col1:
                    st.markdown(
                        f"**📄 {document.original_name}**"
                    )

                    st.caption(
                        f"Status: {document.status}"
                    )

                    st.caption(
                        f"Document ID: {document.id}"
                    )

                    if document.uploaded_at:
                            st.caption(
                                f"Uploaded: {document.uploaded_at:%Y-%m-%d %H:%M}"
                            )

                with col2:
                    if document.status == "completed":
                        st.success("Indexed")
                    elif document.status == "failed":
                        st.error("Failed")
                    else:
                        st.warning("Processing")




def render_delete_confirmation(document):

    key = f"delete_confirm_{document.id}"

    if st.button(
        "🗑️ Delete",
        key=f"delete_{document.id}",
    ):
        st.session_state[key] = True

    if st.session_state.get(key, False):

        st.warning(
            f"Are you sure you want to delete "
            f"{document.original_name}?"
        )

        col1, col2 = st.columns(2)

        with col1:
            if st.button(
                "Confirm Delete",
                key=f"confirm_{document.id}",
                type="primary",
            ):

                try:
                    success, message = delete_document_safely(
                        document.id
                    )

                    if success:
                        st.success(message)
                        st.session_state.pop(key, None)
                        st.rerun()
                    else:
                        st.error(message)

                except Exception as error:
                    st.error(f"Deletion failed: {error}")

        with col2:
            if st.button(
                "Cancel",
                key=f"cancel_{document.id}",
            ):
                st.session_state.pop(key, None)
                st.rerun()
