from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.database.models import (
    AppSetting,
    ProviderConfig,
    Document,
    DocumentIngestion,
    Conversation,
    Message
)


# ==========================================
# SETTINGS
# ==========================================

def set_setting(db: Session, key: str, value: str):

    setting = db.get(AppSetting, key)

    if setting:
        setting.value = value
    else:
        setting = AppSetting(key=key, value=value)
        db.add(setting)

    db.commit()

    return setting


def get_setting(db: Session, key: str):

    setting = db.get(AppSetting, key)

    return setting.value if setting else None


# ==========================================
# PROVIDER CONFIGURATION
# ==========================================

def save_provider_config(
    db: Session,
    provider: str,
    model_name: str,
    base_url: str | None = None,
    encrypted_api_key: str | None = None,
    is_active: bool = False
):

    config = db.scalar(
        select(ProviderConfig).where(
            ProviderConfig.provider == provider
        )
    )

    if config is None:
        config = ProviderConfig(provider=provider)
        db.add(config)

    config.model_name = model_name
    config.base_url = base_url
    config.encrypted_api_key = encrypted_api_key
    config.is_active = is_active

    if is_active:
        db.query(ProviderConfig).filter(
            ProviderConfig.provider != provider
        ).update({"is_active": False})

    db.commit()
    db.refresh(config)

    return config


def get_active_provider(db: Session):

    return db.scalar(
        select(ProviderConfig).where(
            ProviderConfig.is_active.is_(True)
        )
    )


# ==========================================
# DOCUMENTS
# ==========================================

def create_document(db: Session, **kwargs):

    document = Document(**kwargs)

    db.add(document)
    db.commit()
    db.refresh(document)

    return document


def get_document(db: Session, document_id: str):

    return db.get(Document, document_id)


def get_document_by_hash(db: Session, file_hash: str):

    return db.scalar(
        select(Document).where(
            Document.file_hash == file_hash
        )
    )


def list_documents(db: Session, search: str | None = None):

    query = select(Document).order_by(
        Document.uploaded_at.desc()
    )

    if search:
        query = query.where(
            Document.name.ilike(f"%{search}%")
        )

    return list(db.scalars(query).all())


def update_document_status(
    db: Session,
    document_id: str,
    status: str,
    total_chunks: int | None = None,
    error_message: str | None = None
):

    document = get_document(db, document_id)

    if not document:
        return None

    document.status = status
    document.error_message = error_message

    if total_chunks is not None:
        document.total_chunks = total_chunks

    db.commit()
    db.refresh(document)

    return document


def delete_document_record(db: Session, document_id: str):

    document = get_document(db, document_id)

    if document is None:
        return False

    db.delete(document)
    db.commit()

    return True


def count_documents(db: Session):

    return db.scalar(
        select(func.count()).select_from(Document)
    ) or 0


def count_chunks(db: Session):

    return db.scalar(
        select(func.sum(Document.total_chunks))
    ) or 0


# ==========================================
# INGESTION
# ==========================================

def create_ingestion(db: Session, document_id: str):

    ingestion = DocumentIngestion(
        document_id=document_id,
        status="pending"
    )

    db.add(ingestion)
    db.commit()
    db.refresh(ingestion)

    return ingestion


def update_ingestion(
    db: Session,
    ingestion_id: str,
    status: str,
    total_pages: int = 0,
    total_chunks: int = 0,
    error_message: str | None = None
):

    ingestion = db.get(DocumentIngestion, ingestion_id)

    if not ingestion:
        return None

    ingestion.status = status
    ingestion.total_pages = total_pages
    ingestion.total_chunks = total_chunks
    ingestion.error_message = error_message

    db.commit()
    db.refresh(ingestion)

    return ingestion


# ==========================================
# CONVERSATIONS
# ==========================================

def create_conversation(
    db: Session,
    title: str = "New Conversation",
    provider: str | None = None,
    model_name: str | None = None
):

    conversation = Conversation(
        title=title,
        provider=provider,
        model_name=model_name
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    return conversation


def get_conversation(db: Session, conversation_id: str):

    return db.get(Conversation, conversation_id)


def list_conversations(db: Session):

    return list(
        db.scalars(
            select(Conversation).order_by(
                Conversation.updated_at.desc()
            )
        ).all()
    )


def rename_conversation(
    db: Session,
    conversation_id: str,
    title: str
):

    conversation = get_conversation(db, conversation_id)

    if not conversation:
        return None

    conversation.title = title

    db.commit()
    db.refresh(conversation)

    return conversation


def delete_conversation(db: Session, conversation_id: str):

    conversation = get_conversation(db, conversation_id)

    if not conversation:
        return False

    db.delete(conversation)
    db.commit()

    return True


# ==========================================
# MESSAGES
# ==========================================

def add_message(
    db: Session,
    conversation_id: str,
    role: str,
    content: str,
    sources: list | None = None,
    token_usage: dict | None = None
):

    message = Message(
        conversation_id=conversation_id,
        role=role,
        content=content,
        sources=sources,
        token_usage=token_usage
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    return message


def get_messages(db: Session, conversation_id: str):

    return list(
        db.scalars(
            select(Message)
            .where(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc())
        ).all()
    )