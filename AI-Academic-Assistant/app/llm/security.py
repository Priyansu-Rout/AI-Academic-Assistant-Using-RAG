from cryptography.fernet import Fernet, InvalidToken

from app.config import settings


def get_fernet():

    key = settings.APP_ENCRYPTION_KEY

    if not key:
        raise ValueError(
            "APP_ENCRYPTION_KEY is not configured."
        )

    try:
        return Fernet(key.encode("utf-8"))

    except Exception as exc:
        raise ValueError(
            "Invalid encryption key configuration."
        ) from exc


def encrypt_api_key(api_key: str) -> str:

    if not api_key:
        raise ValueError("API key cannot be empty.")

    encrypted = get_fernet().encrypt(
        api_key.encode("utf-8")
    )

    return encrypted.decode("utf-8")


def decrypt_api_key(encrypted_key: str) -> str:

    if not encrypted_key:
        raise ValueError("Encrypted API key is empty.")

    try:

        decrypted = get_fernet().decrypt(
            encrypted_key.encode("utf-8")
        )

        return decrypted.decode("utf-8")

    except InvalidToken as exc:

        raise ValueError(
            "Unable to decrypt API key. Check the encryption key."
        ) from exc