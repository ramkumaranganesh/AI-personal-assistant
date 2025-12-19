"""
Unit tests for AI conversation API endpoints.
"""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_chat_new_conversation(client: AsyncClient, auth_headers: dict):
    """Test creating a new conversation with chat."""
    chat_request = {
        "message": "Hello, AI assistant!",
        "provider": "claude"
    }

    response = await client.post("/api/v1/ai/chat", json=chat_request, headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "conversation_id" in data
    assert data["provider"] == "claude"
    assert "model" in data
    assert "tokens_used" in data


@pytest.mark.asyncio
async def test_chat_continue_conversation(client: AsyncClient, auth_headers: dict):
    """Test continuing an existing conversation."""
    # Create first message
    first_response = await client.post(
        "/api/v1/ai/chat",
        json={"message": "What is Python?"},
        headers=auth_headers
    )
    conversation_id = first_response.json()["conversation_id"]

    # Continue conversation
    second_response = await client.post(
        "/api/v1/ai/chat",
        json={
            "message": "Tell me more about it",
            "conversation_id": conversation_id
        },
        headers=auth_headers
    )

    assert second_response.status_code == 200
    data = second_response.json()
    assert data["conversation_id"] == conversation_id


@pytest.mark.asyncio
async def test_get_conversations(client: AsyncClient, auth_headers: dict):
    """Test retrieving conversations list."""
    response = await client.get("/api/v1/ai/conversations", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert "conversations" in data
    assert "total" in data
    assert "page" in data
    assert "page_size" in data
    assert "total_pages" in data


@pytest.mark.asyncio
async def test_get_conversation_by_id(client: AsyncClient, auth_headers: dict):
    """Test retrieving a specific conversation."""
    # Create a conversation first
    chat_response = await client.post(
        "/api/v1/ai/chat",
        json={"message": "Test conversation"},
        headers=auth_headers
    )
    conversation_id = chat_response.json()["conversation_id"]

    # Get the conversation
    response = await client.get(
        f"/api/v1/ai/conversations/{conversation_id}",
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == conversation_id
    assert "messages" in data
    assert len(data["messages"]) >= 2  # User + Assistant


@pytest.mark.asyncio
async def test_update_conversation(client: AsyncClient, auth_headers: dict):
    """Test updating conversation title."""
    # Create a conversation
    chat_response = await client.post(
        "/api/v1/ai/chat",
        json={"message": "Test"},
        headers=auth_headers
    )
    conversation_id = chat_response.json()["conversation_id"]

    # Update title
    response = await client.put(
        f"/api/v1/ai/conversations/{conversation_id}",
        json={"title": "Updated Title"},
        headers=auth_headers
    )

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Title"


@pytest.mark.asyncio
async def test_delete_conversation(client: AsyncClient, auth_headers: dict):
    """Test deleting a conversation."""
    # Create a conversation
    chat_response = await client.post(
        "/api/v1/ai/chat",
        json={"message": "Test"},
        headers=auth_headers
    )
    conversation_id = chat_response.json()["conversation_id"]

    # Delete it
    response = await client.delete(
        f"/api/v1/ai/conversations/{conversation_id}",
        headers=auth_headers
    )

    assert response.status_code == 204

    # Verify it's deleted
    get_response = await client.get(
        f"/api/v1/ai/conversations/{conversation_id}",
        headers=auth_headers
    )
    assert get_response.status_code == 404


@pytest.mark.asyncio
async def test_get_providers(client: AsyncClient, auth_headers: dict):
    """Test getting list of available providers."""
    response = await client.get("/api/v1/ai/providers", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert "providers" in data
    assert "default_provider" in data
    assert isinstance(data["providers"], list)
    assert len(data["providers"]) > 0

    # Check provider structure
    for provider in data["providers"]:
        assert "name" in provider
        assert "default_model" in provider
        assert "available" in provider


@pytest.mark.asyncio
async def test_chat_with_invalid_conversation_id(client: AsyncClient, auth_headers: dict):
    """Test chat with non-existent conversation ID."""
    response = await client.post(
        "/api/v1/ai/chat",
        json={
            "message": "Test",
            "conversation_id": "00000000-0000-0000-0000-000000000000"
        },
        headers=auth_headers
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_chat_with_invalid_provider(client: AsyncClient, auth_headers: dict):
    """Test chat with invalid provider name."""
    response = await client.post(
        "/api/v1/ai/chat",
        json={
            "message": "Test",
            "provider": "invalid_provider"
        },
        headers=auth_headers
    )

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_unauthorized_ai_access(client: AsyncClient):
    """Test that AI endpoints require authentication."""
    response = await client.post(
        "/api/v1/ai/chat",
        json={"message": "Test"}
    )
    assert response.status_code == 401

    response = await client.get("/api/v1/ai/conversations")
    assert response.status_code == 401

    response = await client.get("/api/v1/ai/providers")
    assert response.status_code == 401
