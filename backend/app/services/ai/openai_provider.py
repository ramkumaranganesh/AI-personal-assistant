"""
OpenAI provider implementation using OpenAI SDK.
"""

from typing import AsyncIterator, Dict, Any
from openai import AsyncOpenAI
import logging

from .base import AIProvider, CompletionRequest, CompletionResponse, Message

logger = logging.getLogger(__name__)


class OpenAIProvider(AIProvider):
    """OpenAI provider using OpenAI's API."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize OpenAI provider.

        Args:
            config: Configuration dict with:
                - api_key: OpenAI API key
                - model: Model name (default: gpt-4-turbo-preview)
                - max_tokens: Default max tokens (default: 4096)
                - temperature: Default temperature (default: 0.7)
        """
        super().__init__(config)
        self.api_key = config.get("api_key")
        self.model = config.get("model", "gpt-4-turbo-preview")
        self.max_tokens_default = config.get("max_tokens", 4096)
        self.temperature_default = config.get("temperature", 0.7)

        if not self.api_key:
            raise ValueError("OpenAI API key is required")

        self.client = AsyncOpenAI(api_key=self.api_key)

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """
        Generate a completion using OpenAI.

        Args:
            request: The completion request

        Returns:
            CompletionResponse with OpenAI's response
        """
        try:
            # Convert messages to OpenAI format
            messages = [
                {"role": msg.role, "content": msg.content}
                for msg in request.messages
            ]

            # Prepare API call parameters
            params = {
                "model": request.model or self.model,
                "messages": messages,
                "temperature": request.temperature if request.temperature is not None else self.temperature_default,
            }

            if request.max_tokens:
                params["max_tokens"] = request.max_tokens

            # Make API call
            response = await self.client.chat.completions.create(**params)

            # Extract response
            choice = response.choices[0]
            content = choice.message.content or ""

            return CompletionResponse(
                content=content,
                model=response.model,
                usage={
                    "input_tokens": response.usage.prompt_tokens if response.usage else 0,
                    "output_tokens": response.usage.completion_tokens if response.usage else 0,
                    "total_tokens": response.usage.total_tokens if response.usage else 0
                },
                finish_reason=choice.finish_reason or "complete"
            )

        except Exception as e:
            logger.error(f"OpenAI API error: {e}")
            raise

    async def stream_complete(self, request: CompletionRequest) -> AsyncIterator[str]:
        """
        Stream a completion using OpenAI.

        Args:
            request: The completion request

        Yields:
            String chunks of OpenAI's response
        """
        try:
            # Convert messages to OpenAI format
            messages = [
                {"role": msg.role, "content": msg.content}
                for msg in request.messages
            ]

            # Prepare API call parameters
            params = {
                "model": request.model or self.model,
                "messages": messages,
                "temperature": request.temperature if request.temperature is not None else self.temperature_default,
                "stream": True,
            }

            if request.max_tokens:
                params["max_tokens"] = request.max_tokens

            # Stream API call
            stream = await self.client.chat.completions.create(**params)

            async for chunk in stream:
                if chunk.choices and chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(f"OpenAI streaming error: {e}")
            raise

    async def health_check(self) -> bool:
        """
        Check if OpenAI API is accessible.

        Returns:
            True if API is accessible, False otherwise
        """
        try:
            # Simple test message
            test_request = CompletionRequest(
                messages=[Message(role="user", content="Hello")],
                max_tokens=10
            )
            await self.complete(test_request)
            return True
        except Exception as e:
            logger.error(f"OpenAI health check failed: {e}")
            return False

    @property
    def name(self) -> str:
        """Get provider name."""
        return "openai"

    @property
    def default_model(self) -> str:
        """Get default model."""
        return self.model
