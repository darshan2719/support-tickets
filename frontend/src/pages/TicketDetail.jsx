import { useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import api from '../api/client';
import { useAuth } from '../context/AuthContext';
import Badge from '../components/Badge';
import Spinner from '../components/Spinner';

const VALID_TRANSITIONS = {
  open:        ['in_progress'],
  in_progress: ['resolved', 'open'],
  resolved:    ['closed'],
  closed:      [],
};

export default function TicketDetail() {
  const { id }      = useParams();
  const navigate    = useNavigate();
  const queryClient = useQueryClient();
  const { user }    = useAuth();
  const [newStatus, setNewStatus] = useState('');

  const { data: ticket, isLoading } = useQuery({
    queryKey: ['ticket', id],
    queryFn: function() {
      return api.get('/tickets/' + id).then(function(r) { return r.data; });
    },
  });

  const statusMutation = useMutation({
    mutationFn: function(status) {
      return api.patch('/tickets/' + id + '/status', { status: status });
    },
    onSuccess: function() {
      queryClient.invalidateQueries(['ticket', id]);
      queryClient.invalidateQueries(['tickets']);
      setNewStatus('');
    },
  });

  if (isLoading) return <Spinner />;
  if (!ticket)   return <p className="text-gray-400 p-8">Ticket not found.</p>;

  const allowed   = VALID_TRANSITIONS[ticket.status] || [];
  const canUpdate = user && user.role !== 'viewer';

  const fields = [
    { label: 'Status',      value: <Badge type="status" value={ticket.status} /> },
    { label: 'Priority',    value: <Badge type="priority" value={ticket.priority} /> },
    { label: 'Created by',  value: ticket.creator ? ticket.creator.username : '—' },
    { label: 'Assigned to', value: ticket.assigned_user ? ticket.assigned_user.username : 'Unassigned' },
    { label: 'Created at',  value: new Date(ticket.created_at).toLocaleString() },
    { label: 'Resolved at', value: ticket.resolved_at ? new Date(ticket.resolved_at).toLocaleString() : '—' },
  ];

  return (
    <div className="max-w-3xl">
      <button
        onClick={() => navigate('/tickets')}
        className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700 mb-5 transition-colors"
      >
        <span>←</span>
        <span>Back to tickets</span>
      </button>

      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">

        <div className="px-6 py-5 border-b border-gray-100">
          <div className="flex items-start justify-between gap-4">
            <h1 className="text-lg font-semibold text-gray-800 leading-snug">
              {ticket.title}
            </h1>
            <div className="flex gap-2 shrink-0 mt-0.5">
              <Badge type="status"   value={ticket.status} />
              <Badge type="priority" value={ticket.priority} />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-2 sm:grid-cols-3 gap-4 px-6 py-5 bg-gray-50 border-b border-gray-100">
          {fields.map(function(field) {
            return (
              <div key={field.label}>
                <p className="text-xs text-gray-400 uppercase tracking-wide mb-1">
                  {field.label}
                </p>
                <div className="text-sm text-gray-700 font-medium">
                  {field.value}
                </div>
              </div>
            );
          })}
        </div>

        <div className="px-6 py-5 border-b border-gray-100">
          <p className="text-xs text-gray-400 uppercase tracking-wide mb-2">Description</p>
          <p className="text-sm text-gray-700 leading-relaxed">
            {ticket.description || 'No description provided.'}
          </p>
        </div>

        {canUpdate && allowed.length > 0 && (
          <div className="px-6 py-5 bg-gray-50">
            <p className="text-sm font-medium text-gray-700 mb-3">Update Status</p>
            <div className="flex items-center gap-3">
              <select
                value={newStatus}
                onChange={function(e) { setNewStatus(e.target.value); }}
                className="text-sm border border-gray-300 rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
              >
                <option value="">Select new status</option>
                {allowed.map(function(s) {
                  return (
                    <option key={s} value={s}>
                      {s.replace('_', ' ')}
                    </option>
                  );
                })}
              </select>
              <button
                disabled={!newStatus || statusMutation.isPending}
                onClick={function() { statusMutation.mutate(newStatus); }}
                className="bg-blue-600 hover:bg-blue-700 text-white text-sm px-4 py-2 rounded-lg transition-colors disabled:opacity-40"
              >
                {statusMutation.isPending ? 'Updating...' : 'Update status'}
              </button>
            </div>
            {statusMutation.isError && (
              <p className="text-red-600 text-sm mt-2">
                {statusMutation.error && statusMutation.error.response
                  ? statusMutation.error.response.data.detail
                  : 'Update failed'}
              </p>
            )}
            {statusMutation.isSuccess && (
              <p className="text-green-600 text-sm mt-2">Status updated successfully</p>
            )}
          </div>
        )}

      </div>
    </div>
  );
}