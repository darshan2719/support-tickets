import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { useNavigate } from 'react-router-dom';
import api from '../api/client';
import { useAuth } from '../context/AuthContext';
import Badge from '../components/Badge';
import Spinner from '../components/Spinner';

export default function TicketList() {
  const [filters, setFilters] = useState({
    status: 'open', priority: '', page: 1
  });
  const { user }  = useAuth();
  const navigate  = useNavigate();

  const { data, isLoading } = useQuery({
  queryKey: ['tickets', filters],
  queryFn: function() {
    const params = { page: filters.page };
    if (filters.status)   params.status   = filters.status;
    if (filters.priority) params.priority = filters.priority;
    return api.get('/tickets/', { params: params }).then(function(r) {
      return r.data;
    });
  },
  keepPreviousData: true,
});

  const canCreate = user && (user.role === 'admin' || user.role === 'support_agent');

  const statusOptions = ['open', 'in_progress', 'resolved', 'closed'];
  const priorityOptions = ['low', 'medium', 'high'];

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-xl font-semibold text-gray-800">Tickets</h1>
          <p className="text-sm text-gray-500 mt-0.5">
            {data ? data.total : 0} total tickets
          </p>
        </div>
        {canCreate && (
          <button
            onClick={() => navigate('/tickets/new')}
            className="bg-blue-600 hover:bg-blue-700 text-white text-sm font-medium px-4 py-2 rounded-lg transition-colors flex items-center gap-2"
          >
            <span>+</span>
            <span>New Ticket</span>
          </button>
        )}
      </div>

      <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">

        <div className="flex flex-wrap gap-3 p-4 border-b border-gray-100 bg-gray-50">
          <select
            value={filters.status}
            onChange={function(e) {
              setFilters(function(f) {
                return Object.assign({}, f, { status: e.target.value, page: 1 });
              });
            }}
            className="text-sm border border-gray-300 rounded-lg px-3 py-1.5 bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
          >
            <option value="">All Statuses</option>
            {statusOptions.map(function(s) {
              return (
                <option key={s} value={s}>
                  {s.replace('_', ' ')}
                </option>
              );
            })}
          </select>

          <select
            value={filters.priority}
            onChange={function(e) {
              setFilters(function(f) {
                return Object.assign({}, f, { priority: e.target.value, page: 1 });
              });
            }}
            className="text-sm border border-gray-300 rounded-lg px-3 py-1.5 bg-white focus:outline-none focus:ring-2 focus:ring-blue-400"
          >
            <option value="">All Priorities</option>
            {priorityOptions.map(function(p) {
              return (
                <option key={p} value={p}>
                  {p}
                </option>
              );
            })}
          </select>

          <button
            onClick={function() {
              setFilters({ status: '', priority: '', page: 1 });
            }}
            className="text-sm text-gray-500 hover:text-gray-700 px-3 py-1.5 rounded-lg hover:bg-gray-100 transition-colors"
          >
            Clear filters
          </button>
        </div>

        {isLoading ? <Spinner /> : (
          <div>
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-gray-100">
                  <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wide">
                    Title
                  </th>
                  <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wide">
                    Status
                  </th>
                  <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wide">
                    Priority
                  </th>
                  <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wide">
                    Assigned To
                  </th>
                  <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wide">
                    Created
                  </th>
                  <th className="px-5 py-3"></th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-50">
                {data && data.items && data.items.length === 0 && (
                  <tr>
                    <td colSpan={6} className="text-center py-16 text-gray-400 text-sm">
                      No tickets found. Try adjusting your filters.
                    </td>
                  </tr>
                )}
                {data && data.items && data.items.map(function(ticket) {
                  return (
                    <tr
                      key={ticket.id}
                      className="hover:bg-gray-50 transition-colors cursor-pointer"
                      onClick={function() { navigate('/tickets/' + ticket.id); }}
                    >
                      <td className="px-5 py-3.5">
                        <p className="font-medium text-gray-800">{ticket.title}</p>
                        {ticket.description && (
                          <p className="text-xs text-gray-400 mt-0.5 truncate max-w-xs">
                            {ticket.description}
                          </p>
                        )}
                      </td>
                      <td className="px-5 py-3.5">
                        <Badge type="status" value={ticket.status} />
                      </td>
                      <td className="px-5 py-3.5">
                        <Badge type="priority" value={ticket.priority} />
                      </td>
                      <td className="px-5 py-3.5 text-gray-500 text-sm">
                        {ticket.assigned_to ? 'Assigned' : (
                          <span className="text-gray-300">Unassigned</span>
                        )}
                      </td>
                      <td className="px-5 py-3.5 text-gray-500 text-sm">
                        {new Date(ticket.created_at).toLocaleDateString()}
                      </td>
                      <td className="px-5 py-3.5 text-right">
                        <span className="text-blue-600 text-sm font-medium">View</span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>

            <div className="flex items-center justify-between px-5 py-3 border-t border-gray-100">
              <span className="text-sm text-gray-500">
                Page {filters.page} of{' '}
                {data ? Math.ceil(data.total / 20) || 1 : 1}
              </span>
              <div className="flex gap-2">
                <button
                  disabled={filters.page === 1}
                  onClick={function() {
                    setFilters(function(f) {
                      return Object.assign({}, f, { page: f.page - 1 });
                    });
                  }}
                  className="text-sm px-3 py-1.5 rounded-lg border border-gray-300 disabled:opacity-40 hover:bg-gray-50 transition-colors"
                >
                  Previous
                </button>
                <button
                  disabled={!data || !data.items || data.items.length < 20}
                  onClick={function() {
                    setFilters(function(f) {
                      return Object.assign({}, f, { page: f.page + 1 });
                    });
                  }}
                  className="text-sm px-3 py-1.5 rounded-lg border border-gray-300 disabled:opacity-40 hover:bg-gray-50 transition-colors"
                >
                  Next
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}