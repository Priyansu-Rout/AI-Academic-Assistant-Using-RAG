from app.llm.base import BaseLLMProvider

from app.llm.ollama import OllamaProvider
from app.llm.groq import GroqProvider
from app.llm.gemini import GeminiProvider


class LLMManager:

    def __init__(self):

        self.provider: BaseLLMProvider | None = None

    def configure(
        self,
        provider: str,
        model: str,
        api_key: str | None = None,
        base_url: str | None = None
    ):

        provider = provider.lower().strip()

        if provider == "ollama":

            self.provider = OllamaProvider(
                base_url=base_url or "http://localhost:11434",
                model=model
            )

        elif provider == "groq":

            self.provider = GroqProvider(
                api_key=api_key or "",
                model=model
            )

        elif provider in ("gemini", "google gemini"):

            self.provider = GeminiProvider(
                api_key=api_key or "",
                model=model
            )

        else:

            raise ValueError(
                f"Unsupported LLM provider: {provider}"
            )

        return self.provider

    def get_provider(self):

        if self.provider is None:
            raise RuntimeError(
                "LLM provider has not been configured."
            )

        return self.provider

    def generate(self, prompt, system_prompt=None):

        return self.get_provider().generate(
            prompt,
            system_prompt
        )

    def stream(self, prompt, system_prompt=None):

        yield from self.get_provider().stream(
            prompt,
            system_prompt
        )

    def validate_connection(self):

        return self.get_provider().validate_connection()

    def list_models(self):

        return self.get_provider().list_models()