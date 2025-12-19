"""
Pydantic schemas for AI conversation API.
"""

from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field


class MessageSchema(BaseModel):
    """Schema for a single message in a conversation."""
    role: str = Field(..., description="Message role (user, assistant, system)")
    content: str = Field(..., description="Message content")
    timestamp: Optional[str] = Field(None, description="Message timestamp")


class ChatRequest(BaseModel):
    """Schema for creating a chat completion."""
    message: str = Field(..., min_length=1, description="User message")
    conversation_id: Optional[UUID] = Field(None, description="Existing conversation ID")
    provider: Optional[str] = Field(None, description="AI provider (claude, openai, ollama)")
    model: Optional[str] = Field(None, description="Specific model to use")
    temperature: Optional[float] = Field(None, ge=0.0, le=2.0, description="Temperature (0-2)")
    max_tokens: Optional[int] = Field(None, gt=0, description="Maximum tokens")


class ChatResponse(BaseModel):
    """Schema for chat completion response."""
    message: str = Field(..., description="AI response message")
    conversation_id: UUID = Field(..., description="Conversation ID")
    provider: str = Field(..., description="AI provider used")
    model: str = Field(..., description="Model used")
    tokens_used: int = Field(..., description="Tokens used in this completion")


class ConversationCreate(BaseModel):
    """Schema for creating a new conversation."""
    title: Optional[str] = Field(None, max_length=255, description="Conversation title")
    provider: Optional[str] = Field("claude", description="AI provider to use")


class ConversationUpdate(BaseModel):
    """Schema for updating a conversation."""
    title: Optional[str] = Field(None, max_length=255, description="New title")


class ConversationResponse(BaseModel):
    """Schema for conversation response."""
    id: UUID
    user_id: UUID
    title: str
    provider: str
    model: str
    messages: List[MessageSchema]
    total_tokens: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ConversationListResponse(BaseModel):
    """Schema for paginated conversation list."""
    conversations: List[ConversationResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ProviderInfo(BaseModel):
    """Schema for AI provider information."""
    name: str = Field(..., description="Provider name")
    default_model: str = Field(..., description="Default model")
    available: bool = Field(..., description="Whether provider is available")


class ProvidersResponse(BaseModel):
    """Schema for list of available providers."""
    providers: List[ProviderInfo]
    default_provider: str
