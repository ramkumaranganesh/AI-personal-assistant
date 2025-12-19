"""
Base AIProvider interface for multi-provider AI support.
Defines the contract that all AI providers must implement.
"""

from abc import ABC, abstractmethod
from typing import AsyncIterator, List, Dict, Any, Optional
from dataclasses import dataclass


@dataclass
class Message:
    """Represents a chat message."""
    role: str  # 'user', 'assistant', or 'system'
    content: str


@dataclass
class CompletionRequest:
    """Request for AI completion."""
    messages: List[Message]
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None
    model: Optional[str] = None


@dataclass
class CompletionResponse:
    """Response from AI completion."""
    content: str
    model: str
    usage: Dict[str, int]  # tokens used
    finish_reason: str


class AIProvider(ABC):
    """
    Abstract base class for AI providers.

    All AI provider implementations (Claude, OpenAI, Ollama) must inherit
    from this class and implement its methods.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the AI provider with configuration.

        Args:
            config: Provider-specific configuration (API keys, models, etc.)
        """
        self.config = config

    @abstractmethod
    async def complete(self, request: CompletionRequest) -> CompletionResponse:
        """
        Generate a completion for the given messages.

        Args:
            request: The completion request with messages and parameters

        Returns:
            CompletionResponse with the AI's response

        Raises:
            Exception: If the API call fails
        """
        pass

    @abstractmethod
    async def stream_complete(self, request: CompletionRequest) -> AsyncIterator[str]:
        """
        Stream a completion for the given messages.

        Args:
            request: The completion request with messages and parameters

        Yields:
            String chunks of the AI's response as they arrive

        Raises:
            Exception: If the API call fails
        """
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """
        Check if the AI provider is available and functioning.

        Returns:
            True if provider is healthy, False otherwise
        """
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Get the name of this provider (e.g., 'claude', 'openai', 'ollama')."""
        pass

    @property
    @abstractmethod
    def default_model(self) -> str:
        """Get the default model for this provider."""
        pass
