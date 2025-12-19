"""
Ollama provider implementation using httpx for local Ollama instance.
"""

from typing import AsyncIterator, Dict, Any
import httpx
import json
import logging

from .base import AIProvider, CompletionRequest, CompletionResponse, Message

logger = logging.getLogger(__name__)


class OllamaProvider(AIProvider):
    """Ollama provider for local AI models."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Ollama provider.

        Args:
            config: Configuration dict with:
                - base_url: Ollama base URL (default: http://localhost:11434)
                - model: Model name (default: llama2)
                - max_tokens: Default max tokens (default: 4096)
                - temperature: Default temperature (default: 0.7)
        """
        super().__init__(config)
        self.base_url = config.get("base_url", "http://localhost:11434")
        self.model = config.get("model", "llama2")
        self.max_tokens_default = config.get("max_tokens", 4096)
        self.temperature_default = config.get("temperature", 0.7)

        self.client = httpx.AsyncClient(timeout=120.0)

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """
        Generate a completion using Ollama.

        Args:
            request: The completion request

        Returns:
            CompletionResponse with Ollama's response
        """
        try:
            # Build prompt from messages
            prompt = self._build_prompt(request.messages)

            # Prepare API call parameters
            payload = {
                "model": request.model or self.model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": request.temperature if request.temperature is not None else self.temperature_default,
                }
            }

            if request.max_tokens:
                payload["options"]["num_predict"] = request.max_tokens

            # Make API call
            response = await self.client.post(
                f"{self.base_url}/api/generate",
                json=payload
            )
            response.raise_for_status()

            data = response.json()

            return CompletionResponse(
                content=data.get("response", ""),
                model=data.get("model", self.model),
                usage={
                    "input_tokens": data.get("prompt_eval_count", 0),
                    "output_tokens": data.get("eval_count", 0),
                    "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
                },
                finish_reason=data.get("done_reason", "complete")
            )

        except Exception as e:
            logger.error(f"Ollama API error: {e}")
            raise

    async def stream_complete(self, request: CompletionRequest) -> AsyncIterator[str]:
        """
        Stream a completion using Ollama.

        Args:
            request: The completion request

        Yields:
            String chunks of Ollama's response
        """
        try:
            # Build prompt from messages
            prompt = self._build_prompt(request.messages)

            # Prepare API call parameters
            payload = {
                "model": request.model or self.model,
                "prompt": prompt,
                "stream": True,
                "options": {
                    "temperature": request.temperature if request.temperature is not None else self.temperature_default,
                }
            }

            if request.max_tokens:
                payload["options"]["num_predict"] = request.max_tokens

            # Stream API call
            async with self.client.stream(
                "POST",
                f"{self.base_url}/api/generate",
                json=payload
            ) as response:
                response.raise_for_status()

                async for line in response.aiter_lines():
                    if line:
                        try:
                            data = json.loads(line)
                            if "response" in data:
                                yield data["response"]
                        except json.JSONDecodeError:
                            continue

        except Exception as e:
            logger.error(f"Ollama streaming error: {e}")
            raise

    async def health_check(self) -> bool:
        """
        Check if Ollama is accessible.

        Returns:
            True if Ollama is accessible, False otherwise
        """
        try:
            response = await self.client.get(f"{self.base_url}/api/tags")
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False

    def _build_prompt(self, messages: list[Message]) -> str:
        """
        Build a prompt string from messages for Ollama.

        Args:
            messages: List of messages

        Returns:
            Formatted prompt string
        """
        prompt_parts = []

        for msg in messages:
            if msg.role == "system":
                prompt_parts.append(f"System: {msg.content}")
            elif msg.role == "user":
                prompt_parts.append(f"User: {msg.content}")
            elif msg.role == "assistant":
                prompt_parts.append(f"Assistant: {msg.content}")

        prompt_parts.append("Assistant:")
        return "\n\n".join(prompt_parts)

    @property
    def name(self) -> str:
        """Get provider name."""
        return "ollama"

    @property
    def default_model(self) -> str:
        """Get default model."""
        return self.model

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.client.aclose()
