from typing import Iterator

import requests

from langchain_ollama import ChatOllama

from app.llm.base import BaseLLMProvider


class OllamaProvider(BaseLLMProvider):

    def __init__(
        self,
        base_url: str = "http://localhost:11434",
        model: str = "qwen3.5:4b"
    ):

        self.base_url = base_url.rstrip("/")

        self.model = model

        self.llm = ChatOllama(
            model=self.model,
            base_url=self.base_url,
            temperature=0.2
        )

    def _messages(self, prompt, system_prompt=None):

        messages = []

        if system_prompt:
            messages.append(
                ("system", system_prompt)
            )

        messages.append(
            ("human", prompt)
        )

        return messages

    def generate(
        self,
        prompt: str,
        system_prompt: str | None = None
    ) -> str:

        response = self.llm.invoke(
            self._messages(prompt, system_prompt)
        )

        return str(response.content)

    def stream(
        self,
        prompt: str,
        system_prompt: str | None = None
    ) -> Iterator[str]:

        for chunk in self.llm.stream(
            self._messages(prompt, system_prompt)
        ):

            if isinstance(chunk.content, str):
                if chunk.content:
                    yield chunk.content

    def validate_connection(self):

        try:

            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )

            response.raise_for_status()

            models = response.json().get("models", [])

            installed = [
                item["name"] for item in models
            ]

            if self.model not in installed and not any(
                name.split(":")[0] == self.model.split(":")[0]
                for name in installed
            ):

                return (
                    False,
                    f"Model '{self.model}' is not installed."
                )

            return True, "Ollama connected successfully."

        except requests.RequestException as exc:

            return False, f"Ollama connection failed: {exc}"

    def list_models(self):

        try:

            response = requests.get(
                f"{self.base_url}/api/tags",
                timeout=5
            )

            response.raise_for_status()

            return [
                model["name"]
                for model in response.json().get("models", [])
            ]

        except requests.RequestException:

            return []

