
from typing import Protocol


class ModelProvider(Protocol):
    """Interface for model inference providers."""

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: dict,
        temperature: float = 0.0,
        timeout: int = 180,
    ) -> str:
        """
        Generate a response and return its content as text.

        Implementations are responsible for communicating
        with their respective inference providers.
        """
        ...
