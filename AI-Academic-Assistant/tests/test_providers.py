import pytest

from cryptography.fernet import Fernet

from app.llm.security import (
    encrypt_api_key,
    decrypt_api_key
)

from app.llm.manager import LLMManager

from app.llm.ollama import OllamaProvider

from app.llm.groq import GroqProvider

from app.llm.gemini import GeminiProvider

import app.llm.security as security


@pytest.fixture(autouse=True)
def encryption_key(monkeypatch):

    key = Fernet.generate_key().decode()

    monkeypatch.setattr(
        security.settings,
        "APP_ENCRYPTION_KEY",
        key
    )


def test_encrypt_decrypt_api_key():

    original = "test-secret-api-key"

    encrypted = encrypt_api_key(original)

    assert encrypted != original

    assert decrypt_api_key(encrypted) == original


def test_invalid_encryption_key(monkeypatch):

    monkeypatch.setattr(
        security.settings,
        "APP_ENCRYPTION_KEY",
        ""
    )

    with pytest.raises(ValueError):
        encrypt_api_key("test-key")


def test_ollama_initialization():

    provider = OllamaProvider(
        base_url="http://localhost:11434",
        model="llama3.2"
    )

    assert provider.model == "llama3.2"


def test_groq_initialization():

    provider = GroqProvider(
        api_key="test-key",
        model="test-model"
    )

    assert provider.model == "test-model"


def test_gemini_initialization():

    provider = GeminiProvider(
        api_key="test-key",
        model="gemini-2.5-flash"
    )

    assert provider.model == "gemini-2.5-flash"


def test_groq_requires_api_key():

    with pytest.raises(ValueError):

        GroqProvider(api_key="")


def test_gemini_requires_api_key():

    with pytest.raises(ValueError):

        GeminiProvider(api_key="")


def test_llm_manager_ollama():

    manager = LLMManager()

    manager.configure(
        provider="ollama",
        model="llama3.2"
    )

    assert isinstance(
        manager.get_provider(),
        OllamaProvider
    )


def test_llm_manager_groq():

    manager = LLMManager()

    manager.configure(
        provider="groq",
        model="test-model",
        api_key="test-key"
    )

    assert isinstance(
        manager.get_provider(),
        GroqProvider
    )


def test_llm_manager_gemini():

    manager = LLMManager()

    manager.configure(
        provider="gemini",
        model="gemini-2.5-flash",
        api_key="test-key"
    )

    assert isinstance(
        manager.get_provider(),
        GeminiProvider
    )


def test_unsupported_provider():

    manager = LLMManager()

    with pytest.raises(ValueError):

        manager.configure(
            provider="unknown",
            model="test"
        )