import pytest

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.database.connection import Base

from app.database.models import (
    Document,
    Conversation,
    Message
)

from app.database.repository import (
    create_conversation,
    add_message,
    get_messages,
    delete_conversation,
    create_document,
    get_document,
    delete_document_record
)


@pytest.fixture
def db():

    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False}
    )

    Base.metadata.create_all(engine)

    TestingSession = sessionmaker(
        bind=engine,
        expire_on_commit=False
    )

    session = TestingSession()

    yield session

    session.close()

    engine.dispose()


def test_create_conversation(db):

    conversation = create_conversation(
        db,
        title="Machine Learning"
    )

    assert conversation.id is not None

    assert conversation.title == "Machine Learning"


def test_message_persistence(db):

    conversation = create_conversation(
        db,
        title="RAG Discussion"
    )

    add_message(
        db,
        conversation.id,
        "user",
        "Explain RAG."
    )

    messages = get_messages(db, conversation.id)

    assert len(messages) == 1

    assert messages[0].content == "Explain RAG."


def test_delete_conversation_cascades_messages(db):

    conversation = create_conversation(db)

    add_message(
        db,
        conversation.id,
        "user",
        "Hello"
    )

    conversation_id = conversation.id

    assert delete_conversation(db, conversation_id)

    messages = db.scalars(
        select(Message).where(
            Message.conversation_id == conversation_id
        )
    ).all()

    assert len(messages) == 0


def test_create_document(db):

    document = create_document(
        db,
        name="Machine Learning",
        original_name="ml.pdf",
        file_path="storage/documents/ml.pdf",
        file_size=1024,
        file_hash="a" * 64
    )

    assert document.id is not None

    assert document.status == "uploaded"


def test_delete_document(db):

    document = create_document(
        db,
        name="Deep Learning",
        original_name="dl.pdf",
        file_path="storage/documents/dl.pdf",
        file_size=2048,
        file_hash="b" * 64
    )

    document_id = document.id

    assert delete_document_record(db, document_id)

    assert get_document(db, document_id) is None