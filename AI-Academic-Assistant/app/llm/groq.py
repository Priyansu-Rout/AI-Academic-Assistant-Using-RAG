from typing import Iterator

import requests

from langchain_groq import ChatGroq

from app.llm.base import BaseLLMProvider


class GroqProvider(BaseLLMProvider):

    def __init__(
        self,
        api_key: str,
        model: str = "llama-3.3-70b-versatile"
    ):

        if not api_key:
            raise ValueError("Groq API key is required.")

        self.api_key = api_key
        self.model = model

        self.llm = ChatGroq(
            groq_api_key=api_key,
            model=self.model,
            temperature=0.2,
            max_retries=2
        )

    def _messages(self, prompt, system_prompt=None):

        messages = []

        if system_prompt:
            messages.append(("system", system_prompt))

        messages.append(("human", prompt))

        return messages

    def generate(self, prompt, system_prompt=None):

        response = self.llm.invoke(
            self._messages(prompt, system_prompt)
        )

        return str(response.content)

    def stream(self, prompt, system_prompt=None) -> Iterator[str]:

        for chunk in self.llm.stream(
            self._messages(prompt, system_prompt)
        ):

            if isinstance(chunk.content, str) and chunk.content:
                yield chunk.content

    def validate_connection(self):

        try:

            response = self.llm.invoke(
                [("human", "Reply with OK.")]
            )

            if response.content:
                return True, "Groq connected successfully."

            return False, "Groq returned an empty response."

        except Exception:
            return False, "Groq connection or model validation failed."

    def list_models(self):

        try:

            response = requests.get(
                "https://api.groq.com/openai/v1/models",
                headers={
                    "Authorization": f"Bearer {self.api_key}"
                },
                timeout=10
            )

            response.raise_for_status()

            return sorted([
                model["id"]
                for model in response.json().get("data", [])
            ])

        except requests.RequestException:
            return []