/**
 * Tasks page - Main task management interface.
 */

import React, { useState } from 'react';
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { createTask, updateTask } from '../api/tasks';
import TaskList from '../components/tasks/TaskList';
import TaskForm from '../components/tasks/TaskForm';
import type { Task, TaskCreate, TaskUpdate } from '../types/task';

const Tasks: React.FC = () => {
  const queryClient = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [editingTask, setEditingTask] = useState<Task | null>(null);

  const createMutation = useMutation({
    mutationFn: createTask,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
      setShowForm(false);
    },
  });

  const updateMutation = useMutation({
    mutationFn: ({ taskId, data }: { taskId: string; data: TaskUpdate }) =>
      updateTask(taskId, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['tasks'] });
      setEditingTask(null);
      setShowForm(false);
    },
  });

  const handleCreate = async (data: TaskCreate) => {
    await createMutation.mutateAsync(data);
  };

  const handleUpdate = async (data: TaskUpdate) => {
    if (editingTask) {
      await updateMutation.mutateAsync({ taskId: editingTask.id, data });
    }
  };

  const handleEdit = (task: Task) => {
    setEditingTask(task);
    setShowForm(true);
  };

  const handleCancel = () => {
    setShowForm(false);
    setEditingTask(null);
  };

  return (
    <div className="min-h-screen bg-gray-100">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Tasks</h1>
          {!showForm && (
            <button
              onClick={() => setShowForm(true)}
              className="px-4 py-2 bg-blue-600 text-white rounded-md hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              + New Task
            </button>
          )}
        </div>

        {/* Task Form (Create/Edit) */}
        {showForm && (
          <div className="mb-6">
            <TaskForm
              initialData={editingTask || undefined}
              onSubmit={editingTask ? handleUpdate : handleCreate}
              onCancel={handleCancel}
              isEdit={!!editingTask}
            />
          </div>
        )}

        {/* Task List */}
        {!showForm && <TaskList onEdit={handleEdit} />}
      </div>
    </div>
  );
};

export default Tasks;
