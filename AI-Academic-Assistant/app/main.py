
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import streamlit as st

from app.config import settings, create_storage_directories
from app.database.connection import init_db
from app.rag.vector_store import initialize_collection
from app.utils.logger import logger
from app.utils.error_handler import handle_error

from app.views import (
    dashboard,
    chat,
    documents,
    settings as settings_page,
    study_tools,
    placement,
)


st.set_page_config(
    page_title="AI Academic Assistant",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def initialize_application():

    create_storage_directories()

    logger.info("Initializing AI Academic Assistant")

    init_db()
    initialize_collection()

    logger.info("Application initialization completed")

    return True


def main():

    try:
        initialize_application()

    except Exception as error:
        handle_error(error, "Application initialization")
        st.stop()

    st.sidebar.title("🎓 Academic AI")
    st.sidebar.caption("Your personal academic assistant")

    pages = {
        "Dashboard": dashboard.render,
        "Chat": chat.render,
        "Documents": documents.render,
        "Study Tools": study_tools.render,
        "Placement Preparation": placement.render,
        "Settings": settings_page.render,
    }

    selected_page = st.sidebar.radio(
        "Navigation",
        list(pages.keys()),
    )

    st.sidebar.divider()
    st.sidebar.caption(f"Version {settings.APP_VERSION}")

    try:
        pages[selected_page]()

    except Exception as error:
        handle_error(error, selected_page)


if __name__ == "__main__":
    main()
