from sqlalchemy.orm import Session

from app.database.repository import (
    save_provider_config,
    get_active_provider
)

from app.llm.manager import LLMManager

from app.llm.security import (
    encrypt_api_key,
    decrypt_api_key
)


def save_configuration(
    db: Session,
    provider: str,
    model: str,
    api_key: str = "",
    base_url: str = ""
):

    provider = provider.lower().strip()

    from app.database.models import ProviderConfig

    existing = db.query(ProviderConfig).filter(
        ProviderConfig.provider == provider
    ).first()

    encrypted_key = (
        existing.encrypted_api_key
        if existing else None
    )

    if provider in ("groq", "gemini"):

        if api_key:
            encrypted_key = encrypt_api_key(api_key)

        if not encrypted_key:
            raise ValueError(
                "API key is required for cloud providers."
            )

    config = save_provider_config(
        db=db,
        provider=provider,
        model_name=model,
        base_url=base_url or None,
        encrypted_api_key=encrypted_key,
        is_active=True
    )

    return config


def get_configured_manager(db: Session):

    config = get_active_provider(db)

    if not config:
        raise RuntimeError(
            "No active LLM provider configured."
        )

    api_key = None

    if config.encrypted_api_key:

        api_key = decrypt_api_key(
            config.encrypted_api_key
        )

    manager = LLMManager()

    manager.configure(
        provider=config.provider,
        model=config.model_name,
        api_key=api_key,
        base_url=config.base_url
    )

    return manager


def validate_configuration(
    provider: str,
    model: str,
    api_key: str = "",
    base_url: str = ""
):

    manager = LLMManager()

    manager.configure(
        provider=provider,
        model=model,
        api_key=api_key or None,
        base_url=base_url or None
    )

    return manager.validate_connection()