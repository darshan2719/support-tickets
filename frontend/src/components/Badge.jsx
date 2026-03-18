export default function Badge({ type, value }) {
  const statusColors = {
    open:        'bg-blue-100 text-blue-700',
    in_progress: 'bg-yellow-100 text-yellow-700',
    resolved:    'bg-green-100 text-green-700',
    closed:      'bg-gray-100 text-gray-500',
  };

  const priorityColors = {
    low:    'bg-green-100 text-green-700',
    medium: 'bg-yellow-100 text-yellow-700',
    high:   'bg-red-100 text-red-700',
  };

  const roleColors = {
    admin:         'bg-purple-100 text-purple-700',
    support_agent: 'bg-blue-100 text-blue-700',
    viewer:        'bg-gray-100 text-gray-600',
  };

  let colorClass = 'bg-gray-100 text-gray-600';
  if (type === 'status')   colorClass = statusColors[value]   || colorClass;
  if (type === 'priority') colorClass = priorityColors[value] || colorClass;
  if (type === 'role')     colorClass = roleColors[value]     || colorClass;

  const label = value ? value.replace(/_/g, ' ') : '';

  return (
    <span className={'inline-block px-2 py-0.5 rounded-full text-xs font-medium capitalize ' + colorClass}>
      {label}
    </span>
  );
}