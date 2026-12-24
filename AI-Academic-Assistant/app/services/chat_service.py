from sqlalchemy.orm import Session

from app.database.repository import (
    create_conversation,
    get_conversation,
    add_message,
    get_messages,
    rename_conversation
)

from app.services.provider_service import (
    get_configured_manager
)

from app.rag.chain import ask_rag, stream_rag


def create_new_chat(
    db: Session,
    title: str = "New Conversation"
):

    manager = get_configured_manager(db)

    provider = manager.get_provider()

    return create_conversation(
        db=db,
        title=title,
        provider=provider.__class__.__name__,
        model_name=provider.model
    )


def get_chat_history(
    db: Session,
    conversation_id: str
) -> list[dict]:

    messages = get_messages(
        db,
        conversation_id
    )

    return [
        {
            "role": message.role,
            "content": message.content
        }
        for message in messages
    ]

DEFAULT_TITLE = "New Conversation"


def make_title(question: str, max_length: int = 40) -> str:

    text = " ".join(question.split())

    if len(text) <= max_length:
        return text

    return text[:max_length - 1].rstrip() + "…"

def send_message(
    db: Session,
    conversation_id: str,
    question: str,
    document_ids: list[str] | None = None
) -> dict:

    conversation = get_conversation(
        db,
        conversation_id
    )

    if not conversation:
        raise ValueError("Conversation not found.")

    manager = get_configured_manager(db)

    history = get_chat_history(
        db,
        conversation_id
    )

    # Save the user's question.
    add_message(
        db=db,
        conversation_id=conversation_id,
        role="user",
        content=question
    )

    result = ask_rag(
        manager=manager,
        question=question,
        chat_history=history,
        document_ids=document_ids
    )

    # Save the assistant response and source metadata.
    add_message(
        db=db,
        conversation_id=conversation_id,
        role="assistant",
        content=result["answer"],
        sources=result["sources"]
    )

    return result


def send_message_stream(
    db: Session,
    conversation_id: str,
    question: str,
    document_ids: list[str] | None = None
):

    conversation = get_conversation(
        db,
        conversation_id
    )

    if not conversation:
        raise ValueError("Conversation not found.")

    manager = get_configured_manager(db)

    history = get_chat_history(
        db,
        conversation_id
    )

    add_message(
        db=db,
        conversation_id=conversation_id,
        role="user",
        content=question
    )

    if conversation.title == DEFAULT_TITLE:
        rename_conversation(
            db,
            conversation_id,
            make_title(question)
        )

    answer_parts = []
    sources = []

    for event in stream_rag(
        manager=manager,
        question=question,
        chat_history=history,
        document_ids=document_ids
    ):

        if event["type"] == "token":

            answer_parts.append(event["content"])

            yield event

        elif event["type"] == "answer":

            answer_parts.append(event["content"])

            yield event

        elif event["type"] == "sources":

            sources = event["content"]

            yield event

    final_answer = "".join(answer_parts)

    add_message(
        db=db,
        conversation_id=conversation_id,
        role="assistant",
        content=final_answer,
        sources=sources
    )