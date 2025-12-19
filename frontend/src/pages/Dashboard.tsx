/**
 * Dashboard page component
 */

import React from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const Dashboard: React.FC = () => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <div className="min-h-screen bg-secondary-50">
      {/* Header */}
      <header className="bg-white shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4 flex justify-between items-center">
          <h1 className="text-2xl font-bold text-secondary-900">
            AI Personal Assistant
          </h1>
          <button
            onClick={handleLogout}
            className="px-4 py-2 text-sm font-medium text-secondary-700 hover:text-secondary-900 hover:bg-secondary-100 rounded-lg transition-colors"
          >
            Logout
          </button>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <div className="bg-white rounded-lg shadow p-6">
          <h2 className="text-xl font-semibold text-secondary-900 mb-4">
            Welcome, {user?.full_name || user?.username}!
          </h2>

          <div className="space-y-4">
            <div className="border-b border-secondary-200 pb-4">
              <p className="text-sm text-secondary-600">Email</p>
              <p className="text-secondary-900">{user?.email}</p>
            </div>

            <div className="border-b border-secondary-200 pb-4">
              <p className="text-sm text-secondary-600">Username</p>
              <p className="text-secondary-900">{user?.username}</p>
            </div>

            <div className="border-b border-secondary-200 pb-4">
              <p className="text-sm text-secondary-600">Account Status</p>
              <p className="text-secondary-900">
                {user?.is_verified ? (
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                    Verified
                  </span>
                ) : (
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800">
                    Not Verified
                  </span>
                )}
              </p>
            </div>
          </div>

          <div className="mt-8">
            <h3 className="text-lg font-medium text-secondary-900 mb-4">Quick Access</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div
                onClick={() => navigate('/tasks')}
                className="border border-secondary-200 rounded-lg p-4 hover:border-primary-500 hover:shadow transition-all cursor-pointer"
              >
                <h4 className="font-medium text-secondary-900 mb-2">Task Management</h4>
                <p className="text-sm text-secondary-600">Manage your tasks with reminders</p>
              </div>

              <div
                onClick={() => navigate('/chat')}
                className="border border-secondary-200 rounded-lg p-4 hover:border-primary-500 hover:shadow transition-all cursor-pointer"
              >
                <h4 className="font-medium text-secondary-900 mb-2">AI Assistant</h4>
                <p className="text-sm text-secondary-600">Chat with AI (Claude, OpenAI, Ollama)</p>
              </div>

              <div className="border border-secondary-200 rounded-lg p-4 hover:border-primary-500 hover:shadow transition-all cursor-not-allowed opacity-50">
                <h4 className="font-medium text-secondary-900 mb-2">Knowledge Base</h4>
                <p className="text-sm text-secondary-600">Coming in Phase 4</p>
              </div>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
};

export default Dashboard;
