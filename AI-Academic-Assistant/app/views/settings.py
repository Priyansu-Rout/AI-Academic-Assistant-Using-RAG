import streamlit as st

from app.database.connection import SessionLocal

from app.database.repository import get_active_provider

from app.services.provider_service import (
    save_configuration,
    validate_configuration
)


def render():

    st.title("⚙️ Settings")

    st.subheader("LLM Provider")

    providers = [
        "Ollama",
        "Groq",
        "Gemini"
    ]

    with SessionLocal() as db:
        active = get_active_provider(db)

    default_provider = (
        active.provider.capitalize()
        if active else "Ollama"
    )

    if default_provider not in providers:
        default_provider = "Ollama"

    provider = st.selectbox(
        "Select AI Provider",
        providers,
        index=providers.index(default_provider)
    )

    st.divider()

    api_key = ""
    base_url = ""

    if provider == "Ollama":

        st.markdown("### Local Ollama")

        base_url = st.text_input(
            "Ollama Base URL",
            value="http://localhost:11434"
        )

        model = st.text_input(
            "Model Name",
            value=(
                active.model_name
                if active and active.provider == "ollama"
                else "qwen3.5:4b"
            )
        )

    elif provider == "Groq":

        st.markdown("### Groq Cloud")

        api_key = st.text_input(
            "Groq API Key",
            type="password",
            help="Your API key is encrypted before database storage."
        )

        model = st.text_input(
            "Model Name",
            value=(
                active.model_name
                if active and active.provider == "groq"
                else "llama-3.3-70b-versatile"
            )
        )

    else:

        st.markdown("### Google Gemini")

        api_key = st.text_input(
            "Gemini API Key",
            type="password"
        )

        model = st.text_input(
            "Model Name",
            value=(
                active.model_name
                if active and active.provider == "gemini"
                else "gemini-2.5-flash"
            )
        )

    st.divider()

    col1, col2 = st.columns(2)

    with col1:

        if st.button(
            "Test Connection",
            use_container_width=True
        ):

            try:

                with st.spinner("Testing connection..."):

                    success, message = validate_configuration(
                        provider=provider,
                        model=model,
                        api_key=api_key,
                        base_url=base_url
                    )

                if success:
                    st.success(message)
                else:
                    st.error(message)

            except Exception:
                st.error(
                    "Connection test failed. Check your configuration."
                )

    with col2:

        if st.button(
            "Save Configuration",
            type="primary",
            use_container_width=True
        ):

            try:

                with SessionLocal() as db:

                    save_configuration(
                        db=db,
                        provider=provider,
                        model=model,
                        api_key=api_key,
                        base_url=base_url
                    )

                st.success(
                    f"{provider} configuration saved successfully."
                )

            except Exception:
                st.error(
                    "Unable to save configuration. Check your settings."
                )

    st.divider()

    st.subheader("Current Configuration")

    with SessionLocal() as db:

        active = get_active_provider(db)

        if active:

            st.success("An LLM provider is configured.")

            st.write(f"**Provider:** {active.provider}")

            st.write(f"**Model:** {active.model_name}")

            if active.provider == "ollama":
                st.write(f"**URL:** {active.base_url}")

            st.caption("API credentials are not displayed.")

        else:

            st.info("No active provider configured.")