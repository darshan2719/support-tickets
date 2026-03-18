import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import Badge from './Badge';

export default function Navbar() {
  const { user, logout } = useAuth();
  const navigate  = useNavigate();
  const location  = useLocation();

  const links = [
    { path: '/tickets',   label: 'Tickets' },
    { path: '/analytics', label: 'Analytics' },
  ];

  if (user && user.role === 'admin') {
    links.push({ path: '/users', label: 'Users' });
  }

  return (
    <nav className="bg-white border-b border-gray-200 px-6 py-0 flex items-center justify-between sticky top-0 z-10 h-14">
      <div className="flex items-center gap-6 h-full">
        <span
          onClick={() => navigate('/tickets')}
          className="text-blue-600 font-semibold text-base cursor-pointer select-none"
        >
          SupportDesk
        </span>
        <div className="flex h-full">
          {links.map(function(link) {
            const isActive = location.pathname.startsWith(link.path);
            return (
              <button
                key={link.path}
                onClick={() => navigate(link.path)}
                className={
                  'px-4 text-sm font-medium border-b-2 transition-colors h-full ' +
                  (isActive
                    ? 'border-blue-600 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300')
                }
              >
                {link.label}
              </button>
            );
          })}
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <div className="w-7 h-7 rounded-full bg-blue-100 flex items-center justify-center text-blue-700 text-xs font-semibold">
            {user && user.username ? user.username[0].toUpperCase() : 'U'}
          </div>
          <span className="text-sm text-gray-700 font-medium">{user && user.username}</span>
          {user && <Badge type="role" value={user.role} />}
        </div>
        <button
          onClick={logout}
          className="text-sm text-gray-500 hover:text-red-600 px-3 py-1.5 rounded-md hover:bg-red-50 transition-colors border border-gray-200"
        >
          Logout
        </button>
      </div>
    </nav>
  );
}