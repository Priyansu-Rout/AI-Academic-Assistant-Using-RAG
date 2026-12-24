from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


ROOT_DIR = Path(__file__).resolve().parent.parent

STORAGE_DIR = ROOT_DIR / "storage"
DOCUMENT_DIR = STORAGE_DIR / "documents"
DATABASE_DIR = STORAGE_DIR / "database"
QDRANT_DIR = STORAGE_DIR / "qdrant"
MODEL_DIR = STORAGE_DIR / "models"


class Settings(BaseSettings):

    APP_NAME: str = "AI Academic Assistant"

    APP_VERSION: str = "1.0.0"

    APP_ENCRYPTION_KEY: str = ""

    EMBEDDING_MODEL: str = "sentence-transformers/all-MiniLM-L6-v2"

    EMBEDDING_DIMENSION: int = 384

    EMBEDDING_DEVICE: str = "cpu"

    CHUNK_SIZE: int = 800

    CHUNK_OVERLAP: int = 150

    RETRIEVAL_TOP_K: int = 5

    QDRANT_COLLECTION: str = "academic_documents"

    OLLAMA_BASE_URL: str = "http://localhost:11434"

    DATABASE_URL: str = f"sqlite:///{(DATABASE_DIR / 'academic.db').as_posix()}"

    model_config = SettingsConfigDict(
        env_file=(ROOT_DIR / ".env"),
        extra="ignore"
    )


settings = Settings()


def create_storage_directories():

    for directory in [
        DOCUMENT_DIR,
        DATABASE_DIR,
        QDRANT_DIR,
        MODEL_DIR
    ]:
        directory.mkdir(parents=True, exist_ok=True)