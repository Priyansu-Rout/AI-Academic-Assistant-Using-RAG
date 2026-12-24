import hashlib
from pathlib import Path
from uuid import uuid4

from sqlalchemy.orm import Session

from app.config import DOCUMENT_DIR, create_storage_directories

from app.database.models import Document

from app.rag.ingestion import ingest_document

from app.rag.vector_store import delete_document_vectors


MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB


def process_uploaded_pdf(
    db: Session,
    uploaded_file
) -> dict:

    create_storage_directories()

    original_name = Path(uploaded_file.name).name

    if Path(original_name).suffix.lower() != ".pdf":
        raise ValueError("Only PDF files are supported.")

    file_bytes = uploaded_file.getvalue()

    if not file_bytes:
        raise ValueError("Uploaded file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE:
        raise ValueError("PDF exceeds the 50 MB size limit.")

    if not file_bytes.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF file.")

    file_hash = hashlib.sha256(file_bytes).hexdigest()

    # Check for an already uploaded file.
    existing = db.query(Document).filter(
        Document.file_hash == file_hash
    ).first()

    if existing and existing.status != "failed":

        return {
            "success": False,
            "duplicate": True,
            "document_id": existing.id,
            "message": "This PDF has already been uploaded."
        }
    
    if existing and existing.status == "failed":
        Path(existing.file_path).unlink(missing_ok=True)
        db.delete(existing)
        db.commit()

    document_id = str(uuid4())

    stored_path = DOCUMENT_DIR / f"{document_id}.pdf"

    stored_path.write_bytes(file_bytes)

    document = Document(
        id=document_id,
        name=Path(original_name).stem,
        original_name=original_name,
        file_path=str(stored_path.resolve()),
        file_size=len(file_bytes),
        file_hash=file_hash,
        total_pages=0,
        total_chunks=0,
        status="processing",
        error_message=None
    )

    try:

        db.add(document)
        db.commit()
        db.refresh(document)

    except Exception:

        db.rollback()

        stored_path.unlink(missing_ok=True)

        raise

    try:

        result = ingest_document(
            document_id=document.id,
            document_name=document.original_name,
            file_path=document.file_path
        )

        document.total_pages = result["total_pages"]
        document.total_chunks = result["total_chunks"]
        document.status = "completed"
        document.error_message = None

        db.commit()

        return {
            "success": True,
            "duplicate": False,
            "document_id": document.id,
            "total_pages": document.total_pages,
            "total_chunks": document.total_chunks,
            "message": result["message"]
        }

    except Exception as exc:

        db.rollback()

        failed_document = db.query(Document).filter(
            Document.id == document_id
        ).first()

        if failed_document:

            failed_document.status = "failed"
            failed_document.error_message = str(exc)[:2000]

            db.commit()

        return {
            "success": False,
            "duplicate": False,
            "document_id": document_id,
            "message": f"PDF ingestion failed: {exc}"
        }


def delete_document(
    db: Session,
    document_id: str
) -> bool:

    document = db.query(Document).filter(
        Document.id == document_id
    ).first()

    if not document:
        return False

    # Remove Qdrant vectors first.
    delete_document_vectors(document_id)

    # Remove the stored PDF.
    file_path = Path(document.file_path)

    if file_path.exists():
        file_path.unlink()

    # Remove database record.
    db.delete(document)
    db.commit()

    return True