/**
 * AI chat API client functions.
 */

import apiClient from './client';
import type {
  ChatRequest,
  ChatResponse,
  Conversation,
  ConversationListResponse,
  ProvidersResponse,
} from '../types/conversation';

/**
 * Send a chat message and get AI response.
 */
export const sendChatMessage = async (request: ChatRequest): Promise<ChatResponse> => {
  const response = await apiClient.post<ChatResponse>('/ai/chat', request);
  return response.data;
};

/**
 * Get paginated list of conversations.
 */
export const getConversations = async (
  page: number = 1,
  pageSize: number = 20
): Promise<ConversationListResponse> => {
  const response = await apiClient.get<ConversationListResponse>('/ai/conversations', {
    params: { page, page_size: pageSize },
  });
  return response.data;
};

/**
 * Get a specific conversation by ID.
 */
export const getConversation = async (conversationId: string): Promise<Conversation> => {
  const response = await apiClient.get<Conversation>(`/ai/conversations/${conversationId}`);
  return response.data;
};

/**
 * Update a conversation (e.g., rename).
 */
export const updateConversation = async (
  conversationId: string,
  title: string
): Promise<Conversation> => {
  const response = await apiClient.put<Conversation>(
    `/ai/conversations/${conversationId}`,
    { title }
  );
  return response.data;
};

/**
 * Delete a conversation.
 */
export const deleteConversation = async (conversationId: string): Promise<void> => {
  await apiClient.delete(`/ai/conversations/${conversationId}`);
};

/**
 * Get list of available AI providers.
 */
export const getProviders = async (): Promise<ProvidersResponse> => {
  const response = await apiClient.get<ProvidersResponse>('/ai/providers');
  return response.data;
};
