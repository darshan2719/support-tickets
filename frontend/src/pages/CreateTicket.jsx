import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import api from '../api/client';

export default function CreateTicket() {
  const navigate    = useNavigate();
  const queryClient = useQueryClient();
  const [form, setForm] = useState({
    title: '', description: '', priority: 'medium', assigned_to: ''
  });
  const [error, setError] = useState('');

  const { data: agents } = useQuery({
    queryKey: ['agents'],
    queryFn: function() {
      return api.get('/users/agents/list').then(function(r) { return r.data; });
    },
  });

  const mutation = useMutation({
    mutationFn: function(data) { return api.post('/tickets/', data); },
    onSuccess: function() {
      queryClient.invalidateQueries(['tickets']);
      navigate('/tickets');
    },
    onError: function(err) {
      setError(err.response ? err.response.data.detail : 'Failed to create ticket');
    },
  });

  const handleSubmit = function(e) {
    e.preventDefault();
    const payload = Object.assign({}, form);
    if (!payload.assigned_to) delete payload.assigned_to;
    mutation.mutate(payload);
  };

  return (
    <div className="max-w-2xl">
      <button
        onClick={() => navigate('/tickets')}
        className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-5 transition-colors"
      >
        <span>←</span>
        <span>Back to tickets</span>
      </button>

      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
        <div className="px-6 py-5 border-b border-gray-100">
          <h1 className="text-lg font-semibold text-gray-800">Create New Ticket</h1>
          <p className="text-sm text-gray-500 mt-0.5">
            Fill in the details below to create a support ticket
          </p>
        </div>

        <form onSubmit={handleSubmit} className="px-6 py-5 space-y-5">
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded-lg px-4 py-3">
              {error}
            </div>
          )}

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Title <span className="text-red-500">*</span>
            </label>
            <input
              value={form.title}
              onChange={function(e) {
                setForm(function(f) { return Object.assign({}, f, { title: e.target.value }); });
              }}
              required
              placeholder="Brief summary of the issue"
              className="w-full px-4 py-2.5 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-transparent"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1.5">
              Description
            </label>
            <textarea
              value={form.description}
              onChange={function(e) {
                setForm(function(f) { return Object.assign({}, f, { description: e.target.value }); });
              }}
              rows={4}
              placeholder="Provide a detailed description of the issue..."
              className="w-full px-4 py-2.5 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 focus:border-transparent resize-none"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Priority
              </label>
              <select
                value={form.priority}
                onChange={function(e) {
                  setForm(function(f) { return Object.assign({}, f, { priority: e.target.value }); });
                }}
                className="w-full px-4 py-2.5 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 bg-white"
              >
                <option value="low">Low</option>
                <option value="medium">Medium</option>
                <option value="high">High</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1.5">
                Assign To
              </label>
              <select
                value={form.assigned_to}
                onChange={function(e) {
                  setForm(function(f) { return Object.assign({}, f, { assigned_to: e.target.value }); });
                }}
                className="w-full px-4 py-2.5 border border-gray-300 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-400 bg-white"
              >
                <option value="">Unassigned</option>
                {agents && agents.map(function(agent) {
                  return (
                    <option key={agent.id} value={agent.id}>
                      {agent.username}
                    </option>
                  );
                })}
              </select>
            </div>
          </div>

          <div className="flex gap-3 pt-2">
            <button
              type="submit"
              disabled={mutation.isPending}
              className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-6 py-2.5 rounded-lg transition-colors disabled:opacity-50"
            >
              {mutation.isPending ? 'Creating...' : 'Create Ticket'}
            </button>
            <button
              type="button"
              onClick={() => navigate('/tickets')}
              className="text-sm text-gray-600 px-6 py-2.5 rounded-lg border border-gray-300 hover:bg-gray-50 transition-colors"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}