"""
Claude AI provider implementation using Anthropic SDK.
"""

from typing import AsyncIterator, Dict, Any
from anthropic import AsyncAnthropic
import logging

from .base import AIProvider, CompletionRequest, CompletionResponse, Message

logger = logging.getLogger(__name__)


class ClaudeProvider(AIProvider):
    """Claude AI provider using Anthropic's API."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Claude provider.

        Args:
            config: Configuration dict with:
                - api_key: Anthropic API key
                - model: Model name (default: claude-3-5-sonnet-20241022)
                - max_tokens: Default max tokens (default: 4096)
                - temperature: Default temperature (default: 0.7)
        """
        super().__init__(config)
        self.api_key = config.get("api_key")
        self.model = config.get("model", "claude-3-5-sonnet-20241022")
        self.max_tokens_default = config.get("max_tokens", 4096)
        self.temperature_default = config.get("temperature", 0.7)

        if not self.api_key:
            raise ValueError("Claude API key is required")

        self.client = AsyncAnthropic(api_key=self.api_key)

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """
        Generate a completion using Claude.

        Args:
            request: The completion request

        Returns:
            CompletionResponse with Claude's response
        """
        try:
            # Convert messages to Anthropic format
            messages = []
            system_message = None

            for msg in request.messages:
                if msg.role == "system":
                    system_message = msg.content
                else:
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })

            # Prepare API call parameters
            params = {
                "model": request.model or self.model,
                "max_tokens": request.max_tokens or self.max_tokens_default,
                "temperature": request.temperature if request.temperature is not None else self.temperature_default,
                "messages": messages,
            }

            if system_message:
                params["system"] = system_message

            # Make API call
            response = await self.client.messages.create(**params)

            # Extract response content
            content = ""
            for block in response.content:
                if hasattr(block, 'text'):
                    content += block.text

            return CompletionResponse(
                content=content,
                model=response.model,
                usage={
                    "input_tokens": response.usage.input_tokens,
                    "output_tokens": response.usage.output_tokens,
                    "total_tokens": response.usage.input_tokens + response.usage.output_tokens
                },
                finish_reason=response.stop_reason or "complete"
            )

        except Exception as e:
            logger.error(f"Claude API error: {e}")
            raise

    async def stream_complete(self, request: CompletionRequest) -> AsyncIterator[str]:
        """
        Stream a completion using Claude.

        Args:
            request: The completion request

        Yields:
            String chunks of Claude's response
        """
        try:
            # Convert messages to Anthropic format
            messages = []
            system_message = None

            for msg in request.messages:
                if msg.role == "system":
                    system_message = msg.content
                else:
                    messages.append({
                        "role": msg.role,
                        "content": msg.content
                    })

            # Prepare API call parameters
            params = {
                "model": request.model or self.model,
                "max_tokens": request.max_tokens or self.max_tokens_default,
                "temperature": request.temperature if request.temperature is not None else self.temperature_default,
                "messages": messages,
            }

            if system_message:
                params["system"] = system_message

            # Stream API call
            async with self.client.messages.stream(**params) as stream:
                async for text in stream.text_stream:
                    yield text

        except Exception as e:
            logger.error(f"Claude streaming error: {e}")
            raise

    async def health_check(self) -> bool:
        """
        Check if Claude API is accessible.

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
            logger.error(f"Claude health check failed: {e}")
            return False

    @property
    def name(self) -> str:
        """Get provider name."""
        return "claude"

    @property
    def default_model(self) -> str:
        """Get default model."""
        return self.model
