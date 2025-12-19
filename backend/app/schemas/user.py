"""
Pydantic schemas for User model.
Used for request/response validation and serialization.
"""

from datetime import datetime
from typing import Dict, Any
from uuid import UUID
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# Base schema with common fields
class UserBase(BaseModel):
    """Base user schema with common fields."""
    email: EmailStr
    username: str = Field(..., min_length=3, max_length=100)
    full_name: str | None = None


# Schema for user registration
class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: str = Field(..., min_length=8, max_length=100)


# Schema for user login
class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


# Schema for user update
class UserUpdate(BaseModel):
    """Schema for updating user information."""
    full_name: str | None = None
    preferences: Dict[str, Any] | None = None


# Schema for password update
class UserPasswordUpdate(BaseModel):
    """Schema for updating user password."""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)


# Schema for user response (what we return to clients)
class UserResponse(UserBase):
    """Schema for user response."""
    id: UUID
    is_active: bool
    is_verified: bool
    preferences: Dict[str, Any]
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# Schema for user in database (internal use)
class UserInDB(UserResponse):
    """Schema for user as stored in database."""
    hashed_password: str


# Schema for token response
class Token(BaseModel):
    """Schema for authentication token response."""
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# Schema for token data
class TokenData(BaseModel):
    """Schema for data stored in JWT token."""
    sub: str | None = None  # subject (user_id)
    exp: datetime | None = None  # expiration
    type: str | None = None  # token type (access/refresh)


# Schema for refresh token request
class TokenRefresh(BaseModel):
    """Schema for refreshing access token."""
    refresh_token: str
