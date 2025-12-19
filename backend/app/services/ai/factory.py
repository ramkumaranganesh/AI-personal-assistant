"""
AIProvider factory for creating and managing AI provider instances.
"""

from typing import Dict, Any
from functools import lru_cache
import logging

from .base import AIProvider
from .claude import ClaudeProvider
from .openai_provider import OpenAIProvider
from .ollama import OllamaProvider
from .gemini import GeminiProvider
from app.config import settings

logger = logging.getLogger(__name__)


class AIProviderFactory:
    """Factory for creating AI provider instances."""

    _providers: Dict[str, type[AIProvider]] = {
        "claude": ClaudeProvider,
        "openai": OpenAIProvider,
        "ollama": OllamaProvider,
        "gemini": GeminiProvider,
    }

    @classmethod
    def create(cls, provider_name: str, config: Dict[str, Any] | None = None) -> AIProvider:
        """
        Create an AI provider instance.

        Args:
            provider_name: Name of the provider ('claude', 'openai', 'ollama', or 'gemini')
            config: Optional configuration dict. If not provided, uses settings.

        Returns:
            AIProvider instance

        Raises:
            ValueError: If provider_name is not supported
        """
        if provider_name not in cls._providers:
            raise ValueError(
                f"Unknown AI provider: {provider_name}. "
                f"Supported providers: {', '.join(cls._providers.keys())}"
            )

        # Use provided config or build from settings
        if config is None:
            config = cls._get_config_from_settings(provider_name)

        provider_class = cls._providers[provider_name]
        return provider_class(config)

    @classmethod
    def _get_config_from_settings(cls, provider_name: str) -> Dict[str, Any]:
        """
        Build provider configuration from settings.

        Args:
            provider_name: Name of the provider

        Returns:
            Configuration dict for the provider
        """
        if provider_name == "claude":
            return {
                "api_key": settings.AI_API_KEY,
                "model": settings.AI_MODEL,
                "max_tokens": settings.AI_MAX_TOKENS,
                "temperature": settings.AI_TEMPERATURE,
            }
        elif provider_name == "openai":
            return {
                "api_key": settings.OPENAI_API_KEY,
                "model": settings.OPENAI_MODEL,
                "max_tokens": settings.AI_MAX_TOKENS,
                "temperature": settings.AI_TEMPERATURE,
            }
        elif provider_name == "ollama":
            return {
                "base_url": settings.OLLAMA_BASE_URL,
                "model": settings.OLLAMA_MODEL,
                "max_tokens": settings.AI_MAX_TOKENS,
                "temperature": settings.AI_TEMPERATURE,
            }
        elif provider_name == "gemini":
            return {
                "api_key": settings.GEMINI_API_KEY,
                "model": settings.GEMINI_MODEL,
                "max_tokens": settings.AI_MAX_TOKENS,
                "temperature": settings.AI_TEMPERATURE,
            }
        else:
            return {}

    @classmethod
    def get_available_providers(cls) -> list[str]:
        """
        Get list of available provider names.

        Returns:
            List of provider names
        """
        return list(cls._providers.keys())

    @classmethod
    def register_provider(cls, name: str, provider_class: type[AIProvider]):
        """
        Register a new provider type.

        Args:
            name: Provider name
            provider_class: Provider class
        """
        cls._providers[name] = provider_class
        logger.info(f"Registered AI provider: {name}")


@lru_cache()
def get_default_provider() -> AIProvider:
    """
    Get the default AI provider instance (cached).

    Returns:
        AIProvider instance configured from settings
    """
    provider_name = settings.AI_PROVIDER
    return AIProviderFactory.create(provider_name)


def get_provider(provider_name: str | None = None) -> AIProvider:
    """
    Get an AI provider instance.

    Args:
        provider_name: Optional provider name. If None, uses default from settings.

    Returns:
        AIProvider instance
    """
    if provider_name is None:
        return get_default_provider()

    return AIProviderFactory.create(provider_name)
