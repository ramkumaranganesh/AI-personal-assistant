/**
 * TypeScript types for API requests and responses
 */

export interface User {
  id: string;
  email: string;
  username: string;
  full_name: string | null;
  is_active: boolean;
  is_verified: boolean;
  preferences: Record<string, any>;
  created_at: string;
  updated_at: string;
}

export interface LoginRequest {
  username: string;  // email or username
  password: string;
}

export interface RegisterRequest {
  email: string;
  username: string;
  password: string;
  full_name?: string;
}

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface RefreshTokenRequest {
  refresh_token: string;
}

export interface ApiError {
  detail: string;
}
