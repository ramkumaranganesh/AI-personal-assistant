/**
 * TypeScript types for AI conversation management.
 */

export interface Message {
  role: 'user' | 'assistant' | 'system';
  content: string;
  timestamp?: string;
}

export interface ChatRequest {
  message: string;
  conversation_id?: string;
  provider?: string;
  model?: string;
  temperature?: number;
  max_tokens?: number;
}

export interface ChatResponse {
  message: string;
  conversation_id: string;
  provider: string;
  model: string;
  tokens_used: number;
}

export interface Conversation {
  id: string;
  user_id: string;
  title: string;
  provider: string;
  model: string;
  messages: Message[];
  total_tokens: number;
  created_at: string;
  updated_at: string;
}

export interface ConversationListResponse {
  conversations: Conversation[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface ProviderInfo {
  name: string;
  default_model: string;
  available: boolean;
}

export interface ProvidersResponse {
  providers: ProviderInfo[];
  default_provider: string;
}
