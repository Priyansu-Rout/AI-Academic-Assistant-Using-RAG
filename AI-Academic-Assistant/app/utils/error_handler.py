
import streamlit as st

from app.utils.logger import logger


def handle_error(error, context="Application"):
    """
    Log an exception and display a user-friendly message.
    """

    logger.exception("%s failed: %s", context, error)

    st.error(
        f"Something went wrong while processing {context.lower()}."
    )

    with st.expander("View technical details"):
        st.exception(error)
