/**
 * AIChat page - AI assistant chat interface.
 */

import React, { useState, useEffect } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { sendChatMessage, getConversations, getConversation, deleteConversation } from '../api/ai';
import ChatInterface from '../components/chat/ChatInterface';
import type { Conversation } from '../types/conversation';

const AIChat: React.FC = () => {
  const queryClient = useQueryClient();
  const [currentConversationId, setCurrentConversationId] = useState<string | null>(null);
  const [showSidebar, setShowSidebar] = useState(true);

  // Get conversations list
  const { data: conversationsData } = useQuery({
    queryKey: ['conversations'],
    queryFn: () => getConversations(1, 50),
  });

  // Get current conversation
  const { data: currentConversation, isLoading: conversationLoading } = useQuery({
    queryKey: ['conversation', currentConversationId],
    queryFn: () => getConversation(currentConversationId!),
    enabled: !!currentConversationId,
  });

  // Send message mutation
  const sendMessageMutation = useMutation({
    mutationFn: sendChatMessage,
    onSuccess: (response) => {
      // Set conversation ID if this was a new conversation
      if (!currentConversationId) {
        setCurrentConversationId(response.conversation_id);
      }

      // Invalidate queries to refetch
      queryClient.invalidateQueries({ queryKey: ['conversations'] });
      queryClient.invalidateQueries({ queryKey: ['conversation', response.conversation_id] });
    },
  });

  // Delete conversation mutation
  const deleteMutation = useMutation({
    mutationFn: deleteConversation,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['conversations'] });
      if (currentConversationId) {
        setCurrentConversationId(null);
      }
    },
  });

  const handleSendMessage = async (message: string) => {
    await sendMessageMutation.mutateAsync({
      message,
      conversation_id: currentConversationId || undefined,
    });
  };

  const handleNewChat = () => {
    setCurrentConversationId(null);
  };

  const handleSelectConversation = (conversationId: string) => {
    setCurrentConversationId(conversationId);
  };

  const handleDeleteConversation = async (conversationId: string) => {
    if (window.confirm('Are you sure you want to delete this conversation?')) {
      await deleteMutation.mutateAsync(conversationId);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100">
      <div className="flex h-screen">
        {/* Sidebar */}
        {showSidebar && (
          <div className="w-64 bg-white border-r border-gray-200 overflow-y-auto">
            <div className="p-4">
              <button
                onClick={handleNewChat}
                className="w-full px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                + New Chat
              </button>
            </div>

            <div className="px-4 py-2">
              <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">
                Recent Conversations
              </h3>
            </div>

            {conversationsData?.conversations.map((conversation) => (
              <div
                key={conversation.id}
                className={`group px-4 py-3 hover:bg-gray-50 cursor-pointer border-l-4 ${
                  conversation.id === currentConversationId
                    ? 'border-blue-600 bg-blue-50'
                    : 'border-transparent'
                }`}
                onClick={() => handleSelectConversation(conversation.id)}
              >
                <div className="flex items-center justify-between">
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900 truncate">
                      {conversation.title}
                    </p>
                    <p className="text-xs text-gray-500">
                      {conversation.provider} • {conversation.messages.length} messages
                    </p>
                  </div>
                  <button
                    onClick={(e) => {
                      e.stopPropagation();
                      handleDeleteConversation(conversation.id);
                    }}
                    className="ml-2 opacity-0 group-hover:opacity-100 text-red-600 hover:text-red-800"
                  >
                    <svg
                      className="w-4 h-4"
                      fill="none"
                      stroke="currentColor"
                      viewBox="0 0 24 24"
                    >
                      <path
                        strokeLinecap="round"
                        strokeLinejoin="round"
                        strokeWidth={2}
                        d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"
                      />
                    </svg>
                  </button>
                </div>
              </div>
            ))}

            {(!conversationsData || conversationsData.conversations.length === 0) && (
              <div className="px-4 py-8 text-center text-gray-500 text-sm">
                No conversations yet. Start a new chat!
              </div>
            )}
          </div>
        )}

        {/* Main Chat Area */}
        <div className="flex-1 flex flex-col p-4">
          {/* Toggle Sidebar Button */}
          <button
            onClick={() => setShowSidebar(!showSidebar)}
            className="absolute top-4 left-4 p-2 bg-white rounded-lg shadow hover:bg-gray-50 z-10"
          >
            <svg
              className="w-6 h-6 text-gray-600"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M4 6h16M4 12h16M4 18h16"
              />
            </svg>
          </button>

          {/* Chat Interface */}
          <div className="flex-1 mt-12">
            <ChatInterface
              conversation={currentConversation || null}
              onSendMessage={handleSendMessage}
              loading={sendMessageMutation.isPending}
            />
          </div>
        </div>
      </div>
    </div>
  );
};

export default AIChat;
