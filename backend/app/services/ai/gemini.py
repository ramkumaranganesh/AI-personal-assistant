"""
Google Gemini AI provider implementation using Google Generative AI SDK.
"""

from typing import AsyncIterator, Dict, Any
import google.generativeai as genai
import logging

from .base import AIProvider, CompletionRequest, CompletionResponse, Message

logger = logging.getLogger(__name__)


class GeminiProvider(AIProvider):
    """Google Gemini AI provider using Google's Generative AI API."""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Gemini provider.

        Args:
            config: Configuration dict with:
                - api_key: Google API key
                - model: Model name (default: gemini-pro)
                - max_tokens: Default max tokens (default: 4096)
                - temperature: Default temperature (default: 0.7)
        """
        super().__init__(config)
        self.api_key = config.get("api_key")
        self.model_name = config.get("model", "gemini-pro")
        self.max_tokens_default = config.get("max_tokens", 4096)
        self.temperature_default = config.get("temperature", 0.7)

        if not self.api_key:
            raise ValueError("Google API key is required")

        # Configure the API
        genai.configure(api_key=self.api_key)

        # Initialize the model
        self.model = genai.GenerativeModel(self.model_name)

    def _convert_messages_to_gemini_format(self, messages: list[Message]) -> tuple[str, list[dict]]:
        """
        Convert messages to Gemini format.

        Args:
            messages: List of Message objects

        Returns:
            Tuple of (system_instruction, chat_history)
        """
        system_instruction = None
        chat_history = []

        for msg in messages:
            if msg.role == "system":
                system_instruction = msg.content
            elif msg.role == "user":
                chat_history.append({
                    "role": "user",
                    "parts": [msg.content]
                })
            elif msg.role == "assistant":
                chat_history.append({
                    "role": "model",  # Gemini uses "model" instead of "assistant"
                    "parts": [msg.content]
                })

        return system_instruction, chat_history

    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """
        Generate a completion using Gemini.

        Args:
            request: The completion request

        Returns:
            CompletionResponse with Gemini's response
        """
        try:
            # Convert messages to Gemini format
            system_instruction, chat_history = self._convert_messages_to_gemini_format(request.messages)

            # Configure generation settings
            generation_config = genai.GenerationConfig(
                max_output_tokens=request.max_tokens or self.max_tokens_default,
                temperature=request.temperature if request.temperature is not None else self.temperature_default,
            )

            # Create model with system instruction if provided
            if system_instruction:
                model = genai.GenerativeModel(
                    model_name=request.model or self.model_name,
                    generation_config=generation_config,
                    system_instruction=system_instruction
                )
            else:
                model = genai.GenerativeModel(
                    model_name=request.model or self.model_name,
                    generation_config=generation_config
                )

            # If we have chat history, use chat mode
            if len(chat_history) > 1:
                # Start a chat with history (excluding the last user message)
                chat = model.start_chat(history=chat_history[:-1])
                # Send the last user message
                last_message = chat_history[-1]
                response = await chat.send_message_async(last_message["parts"][0])
            else:
                # Single message, use generate_content
                user_message = chat_history[0]["parts"][0] if chat_history else ""
                response = await model.generate_content_async(user_message)

            # Extract response content
            content = response.text if hasattr(response, 'text') else ""

            # Calculate token usage (Gemini provides this in usage_metadata)
            input_tokens = 0
            output_tokens = 0

            if hasattr(response, 'usage_metadata'):
                input_tokens = getattr(response.usage_metadata, 'prompt_token_count', 0)
                output_tokens = getattr(response.usage_metadata, 'candidates_token_count', 0)

            return CompletionResponse(
                content=content,
                model=request.model or self.model_name,
                usage={
                    "input_tokens": input_tokens,
                    "output_tokens": output_tokens,
                    "total_tokens": input_tokens + output_tokens
                },
                finish_reason="complete"
            )

        except Exception as e:
            logger.error(f"Gemini API error: {e}")
            raise

    async def stream_complete(self, request: CompletionRequest) -> AsyncIterator[str]:
        """
        Stream a completion using Gemini.

        Args:
            request: The completion request

        Yields:
            String chunks of Gemini's response
        """
        try:
            # Convert messages to Gemini format
            system_instruction, chat_history = self._convert_messages_to_gemini_format(request.messages)

            # Configure generation settings
            generation_config = genai.GenerationConfig(
                max_output_tokens=request.max_tokens or self.max_tokens_default,
                temperature=request.temperature if request.temperature is not None else self.temperature_default,
            )

            # Create model with system instruction if provided
            if system_instruction:
                model = genai.GenerativeModel(
                    model_name=request.model or self.model_name,
                    generation_config=generation_config,
                    system_instruction=system_instruction
                )
            else:
                model = genai.GenerativeModel(
                    model_name=request.model or self.model_name,
                    generation_config=generation_config
                )

            # If we have chat history, use chat mode
            if len(chat_history) > 1:
                chat = model.start_chat(history=chat_history[:-1])
                last_message = chat_history[-1]
                response = await chat.send_message_async(last_message["parts"][0], stream=True)
            else:
                user_message = chat_history[0]["parts"][0] if chat_history else ""
                response = await model.generate_content_async(user_message, stream=True)

            # Stream the response
            async for chunk in response:
                if hasattr(chunk, 'text'):
                    yield chunk.text

        except Exception as e:
            logger.error(f"Gemini streaming error: {e}")
            raise

    async def health_check(self) -> bool:
        """
        Check if Gemini API is accessible.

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
            logger.error(f"Gemini health check failed: {e}")
            return False

    @property
    def name(self) -> str:
        """Get provider name."""
        return "gemini"

    @property
    def default_model(self) -> str:
        """Get default model."""
        return self.model_name
