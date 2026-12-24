from sqlalchemy.orm import Session

from app.services.provider_service import get_configured_manager


def generate_academic_content(
    db: Session,
    prompt: str,
    system_prompt: str
) -> str:

    manager = get_configured_manager(db)

    response = manager.generate(
        prompt=prompt,
        system_prompt=system_prompt
    )

    return response.strip()


def generate_academic_stream(
    db: Session,
    prompt: str,
    system_prompt: str
):

    manager = get_configured_manager(db)

    yield from manager.stream(
        prompt=prompt,
        system_prompt=system_prompt
    )