"""
Conversation model for storing AI chat history.
"""

from datetime import datetime
from sqlalchemy import Column, String, Text, DateTime, ForeignKey, JSON, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid

from app.database import Base


class Conversation(Base):
    """
    Conversation model for storing AI chat sessions.

    Attributes:
        id: Unique conversation identifier
        user_id: Foreign key to user who owns the conversation
        title: Conversation title (auto-generated from first message)
        provider: AI provider used (claude, openai, ollama)
        model: Specific model used
        messages: JSON array of conversation messages
        total_tokens: Total tokens used in this conversation
        created_at: Conversation creation timestamp
        updated_at: Last update timestamp
    """
    __tablename__ = "conversations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)

    title = Column(String(255), nullable=False)
    provider = Column(String(50), nullable=False, index=True)  # claude, openai, ollama
    model = Column(String(100), nullable=False)

    # Store messages as JSON array: [{"role": "user", "content": "..."}, ...]
    messages = Column(JSON, default=list, nullable=False)

    # Token usage tracking
    total_tokens = Column(Integer, default=0, nullable=False)

    created_at = Column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    user = relationship("User", back_populates="conversations")

    def __repr__(self):
        return f"<Conversation {self.id}: {self.title}>"

    def add_message(self, role: str, content: str):
        """
        Add a message to the conversation.

        Args:
            role: Message role ('user', 'assistant', 'system')
            content: Message content
        """
        if not self.messages:
            self.messages = []

        self.messages.append({
            "role": role,
            "content": content,
            "timestamp": datetime.utcnow().isoformat()
        })

    def get_messages_for_api(self) -> list[dict]:
        """
        Get messages in format suitable for AI API calls.

        Returns:
            List of message dicts without timestamps
        """
        if not self.messages:
            return []

        return [
            {"role": msg["role"], "content": msg["content"]}
            for msg in self.messages
        ]
