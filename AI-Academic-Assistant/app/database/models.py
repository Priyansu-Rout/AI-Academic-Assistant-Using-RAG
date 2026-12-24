import uuid

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    String,
    Integer,
    Text,
    Boolean,
    DateTime,
    ForeignKey,
    JSON,
    BigInteger
)

from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.connection import Base


def generate_uuid():
    return str(uuid.uuid4())


def utc_now():
    return datetime.now(timezone.utc)


# ==========================================
# APPLICATION SETTINGS
# ==========================================

class AppSetting(Base):

    __tablename__ = "app_settings"

    key: Mapped[str] = mapped_column(
        String(100),
        primary_key=True
    )

    value: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now
    )


# ==========================================
# PROVIDER CONFIGURATION
# ==========================================

class ProviderConfig(Base):

    __tablename__ = "provider_configs"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_uuid
    )

    provider: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    model_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    base_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    encrypted_api_key: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=False
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now
    )


# ==========================================
# DOCUMENTS
# ==========================================

class Document(Base):

    __tablename__ = "documents"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_uuid
    )

    name: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )

    original_name: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    file_path: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    file_size: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False
    )

    file_hash: Mapped[str] = mapped_column(
        String(64),
        unique=True,
        nullable=False,
        index=True
    )

    total_pages: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    total_chunks: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="uploaded",
        index=True
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    uploaded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now
    )

    ingestion: Mapped[list["DocumentIngestion"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan"
    )


# ==========================================
# DOCUMENT INGESTION
# ==========================================

class DocumentIngestion(Base):

    __tablename__ = "document_ingestion"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_uuid
    )

    document_id: Mapped[str] = mapped_column(
        ForeignKey("documents.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    status: Mapped[str] = mapped_column(
        String(30),
        default="pending"
    )

    total_pages: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    total_chunks: Mapped[int] = mapped_column(
        Integer,
        default=0
    )

    error_message: Mapped[str | None] = mapped_column(
        Text,
        nullable=True
    )

    started_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    completed_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )

    document: Mapped["Document"] = relationship(
        back_populates="ingestion"
    )


# ==========================================
# CONVERSATIONS
# ==========================================

class Conversation(Base):

    __tablename__ = "conversations"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_uuid
    )

    title: Mapped[str] = mapped_column(
        String(255),
        default="New Conversation"
    )

    provider: Mapped[str | None] = mapped_column(
        String(50),
        nullable=True
    )

    model_name: Mapped[str | None] = mapped_column(
        String(150),
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now,
        onupdate=utc_now
    )

    messages: Mapped[list["Message"]] = relationship(
        back_populates="conversation",
        cascade="all, delete-orphan",
        order_by="Message.created_at"
    )


# ==========================================
# CHAT MESSAGES
# ==========================================

class Message(Base):

    __tablename__ = "messages"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=generate_uuid
    )

    conversation_id: Mapped[str] = mapped_column(
        ForeignKey("conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    role: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    content: Mapped[str] = mapped_column(
        Text,
        nullable=False
    )

    sources: Mapped[list | None] = mapped_column(
        JSON,
        nullable=True
    )

    token_usage: Mapped[dict | None] = mapped_column(
        JSON,
        nullable=True
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=utc_now
    )

    conversation: Mapped["Conversation"] = relationship(
        back_populates="messages"
    )


class DSAProblem(Base):

    __tablename__ = "dsa_problems"

    id = Column(
        String(36),
        primary_key=True,
        default=generate_uuid
    )

    title = Column(String(255), nullable=False)

    topic = Column(String(100), nullable=False)

    difficulty = Column(String(20), nullable=False)

    platform = Column(String(100), default="Other")

    problem_url = Column(String(1000), nullable=True)

    status = Column(
        String(30),
        default="Not Started"
    )

    notes = Column(Text, nullable=True)

    solved_at = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        default=utc_now
    )


class AptitudeAttempt(Base):

    __tablename__ = "aptitude_attempts"

    id = Column(
        String(36),
        primary_key=True,
        default=generate_uuid
    )

    topic = Column(String(100), nullable=False)

    total_questions = Column(Integer, nullable=False)

    correct_answers = Column(Integer, nullable=False)

    time_taken_minutes = Column(Integer, default=0)

    created_at = Column(
        DateTime,
        default=utc_now
    )


class PlacementTodo(Base):

    __tablename__ = "placement_todos"

    id = Column(
        String(36),
        primary_key=True,
        default=generate_uuid
    )

    title = Column(String(255), nullable=False)

    category = Column(String(100), default="General")

    is_completed = Column(Boolean, default=False)

    due_date = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        default=utc_now
    )