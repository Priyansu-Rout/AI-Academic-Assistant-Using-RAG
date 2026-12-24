from abc import ABC, abstractmethod
from typing import Iterator


class BaseLLMProvider(ABC):

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None
    ) -> str:
        pass

    @abstractmethod
    def stream(
        self,
        prompt: str,
        system_prompt: str | None = None
    ) -> Iterator[str]:
        pass

    @abstractmethod
    def validate_connection(self) -> tuple[bool, str]:
        pass

    @abstractmethod
    def list_models(self) -> list[str]:
        pass