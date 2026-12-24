from typing import Iterator

from langchain_google_genai import ChatGoogleGenerativeAI

from app.llm.base import BaseLLMProvider


class GeminiProvider(BaseLLMProvider):

    def __init__(
        self,
        api_key: str,
        model: str = "gemini-2.5-flash"
    ):

        if not api_key:
            raise ValueError("Gemini API key is required.")

        self.api_key = api_key
        self.model = model

        self.llm = ChatGoogleGenerativeAI(
            google_api_key=api_key,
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
                return True, "Google Gemini connected successfully."

            return False, "Gemini returned an empty response."

        except Exception:
            return False, "Gemini connection or model validation failed."

    def list_models(self):

        # Common model choices; actual availability depends on your API key.
        return [
            "gemini-2.5-flash",
            "gemini-2.5-pro"
        ]