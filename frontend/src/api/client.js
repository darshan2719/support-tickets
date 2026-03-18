import axios from 'axios';

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  withCredentials: true,
});

api.interceptors.response.use(
  res => res,
  err => {
    const url = err.config?.url || '';
    const is401 = err.response?.status === 401;
    const isAuthRoute = url.includes('/auth/') || url.includes('/users/me');
    if (is401 && !isAuthRoute) {
      window.location.href = '/login';
    }
    return Promise.reject(err);
  }
);

export default api;