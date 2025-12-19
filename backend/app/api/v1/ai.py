"""
AI chat API endpoints.
Provides chat completion, conversation management, and provider information.
"""

from typing import Optional
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
import logging

from app.database import get_db
from app.models.user import User
from app.models.conversation import Conversation
from app.schemas.conversation import (
    ChatRequest,
    ChatResponse,
    ConversationCreate,
    ConversationUpdate,
    ConversationResponse,
    ConversationListResponse,
    ProviderInfo,
    ProvidersResponse,
)
from app.api.v1.auth import get_current_user
from app.services.ai.factory import AIProviderFactory, get_provider
from app.services.ai.base import Message, CompletionRequest

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["ai"])


@router.post("/chat", response_model=ChatResponse)
async def chat(
    chat_request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Send a chat message and get AI response.

    Creates a new conversation if conversation_id is not provided,
    or continues an existing conversation.

    Args:
        chat_request: Chat request with message and parameters
        current_user: Authenticated user
        db: Database session

    Returns:
        ChatResponse with AI's response

    Raises:
        404: Conversation not found
        400: Invalid provider or model
    """
    conversation = None

    # Get or create conversation
    if chat_request.conversation_id:
        query = select(Conversation).where(
            and_(
                Conversation.id == chat_request.conversation_id,
                Conversation.user_id == current_user.id
            )
        )
        result = await db.execute(query)
        conversation = result.scalar_one_or_none()

        if not conversation:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Conversation not found"
            )
    else:
        # Create new conversation
        provider_name = chat_request.provider or "claude"
        conversation = Conversation(
            user_id=current_user.id,
            title="New Conversation",
            provider=provider_name,
            model=chat_request.model or "",  # Will be set after API call
        )
        db.add(conversation)

    # Get AI provider
    try:
        provider = get_provider(chat_request.provider or conversation.provider)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    # Add user message to conversation
    conversation.add_message("user", chat_request.message)

    # Prepare completion request
    messages = [
        Message(role=msg["role"], content=msg["content"])
        for msg in conversation.get_messages_for_api()
    ]

    completion_request = CompletionRequest(
        messages=messages,
        model=chat_request.model,
        temperature=chat_request.temperature,
        max_tokens=chat_request.max_tokens
    )

    # Get AI response
    try:
        response = await provider.complete(completion_request)
    except Exception as e:
        logger.error(f"AI completion error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"AI provider error: {str(e)}"
        )

    # Add assistant response to conversation
    conversation.add_message("assistant", response.content)

    # Update conversation metadata
    if not conversation.model:
        conversation.model = response.model

    conversation.total_tokens += response.usage.get("total_tokens", 0)

    # Auto-generate title from first message
    if conversation.title == "New Conversation" and len(conversation.messages) >= 2:
        first_message = chat_request.message[:50]
        conversation.title = f"{first_message}..." if len(chat_request.message) > 50 else first_message

    await db.commit()
    await db.refresh(conversation)

    return ChatResponse(
        message=response.content,
        conversation_id=conversation.id,
        provider=conversation.provider,
        model=response.model,
        tokens_used=response.usage.get("total_tokens", 0)
    )


@router.get("/conversations", response_model=ConversationListResponse)
async def get_conversations(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(20, ge=1, le=100, description="Items per page"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get paginated list of user's conversations.

    Args:
        page: Page number
        page_size: Items per page
        current_user: Authenticated user
        db: Database session

    Returns:
        Paginated list of conversations
    """
    # Build query
    query = select(Conversation).where(Conversation.user_id == current_user.id)

    # Count total
    count_query = select(func.count()).select_from(query.subquery())
    total = await db.scalar(count_query)

    # Apply ordering and pagination
    query = query.order_by(Conversation.updated_at.desc())
    offset = (page - 1) * page_size
    query = query.offset(offset).limit(page_size)

    # Execute
    result = await db.execute(query)
    conversations = result.scalars().all()

    # Calculate total pages
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return ConversationListResponse(
        conversations=conversations,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )


@router.get("/conversations/{conversation_id}", response_model=ConversationResponse)
async def get_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Get a specific conversation by ID.

    Args:
        conversation_id: Conversation UUID
        current_user: Authenticated user
        db: Database session

    Returns:
        Conversation details

    Raises:
        404: Conversation not found
    """
    query = select(Conversation).where(
        and_(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
    )

    result = await db.execute(query)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    return conversation


@router.put("/conversations/{conversation_id}", response_model=ConversationResponse)
async def update_conversation(
    conversation_id: UUID,
    update_data: ConversationUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Update a conversation (e.g., rename).

    Args:
        conversation_id: Conversation UUID
        update_data: Updated data
        current_user: Authenticated user
        db: Database session

    Returns:
        Updated conversation

    Raises:
        404: Conversation not found
    """
    query = select(Conversation).where(
        and_(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
    )

    result = await db.execute(query)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Update fields
    if update_data.title is not None:
        conversation.title = update_data.title

    await db.commit()
    await db.refresh(conversation)

    return conversation


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    Delete a conversation.

    Args:
        conversation_id: Conversation UUID
        current_user: Authenticated user
        db: Database session

    Raises:
        404: Conversation not found
    """
    query = select(Conversation).where(
        and_(
            Conversation.id == conversation_id,
            Conversation.user_id == current_user.id
        )
    )

    result = await db.execute(query)
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    await db.delete(conversation)
    await db.commit()


@router.get("/providers", response_model=ProvidersResponse)
async def get_providers(current_user: User = Depends(get_current_user)):
    """
    Get list of available AI providers.

    Args:
        current_user: Authenticated user

    Returns:
        List of providers with availability status
    """
    from app.config import settings

    available_providers = AIProviderFactory.get_available_providers()
    providers_info = []

    for provider_name in available_providers:
        try:
            provider = get_provider(provider_name)
            is_available = await provider.health_check()

            providers_info.append(ProviderInfo(
                name=provider.name,
                default_model=provider.default_model,
                available=is_available
            ))
        except Exception as e:
            logger.warning(f"Provider {provider_name} health check failed: {e}")
            providers_info.append(ProviderInfo(
                name=provider_name,
                default_model="unknown",
                available=False
            ))

    return ProvidersResponse(
        providers=providers_info,
        default_provider=settings.AI_PROVIDER
    )
