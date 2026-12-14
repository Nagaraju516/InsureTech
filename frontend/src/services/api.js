import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem('insuretech_access');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original?._retry) {
      const refresh = localStorage.getItem('insuretech_refresh');
      if (refresh) {
        original._retry = true;
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/refresh/`, { refresh });
          localStorage.setItem('insuretech_access', res.data.access);
          original.headers.Authorization = `Bearer ${res.data.access}`;
          return api(original);
        } catch {
          localStorage.removeItem('insuretech_access');
          localStorage.removeItem('insuretech_refresh');
          localStorage.removeItem('insuretech_user');
        }
      }
    }
    return Promise.reject(error);
  }
);

export const extractApiError = (err, fallback = 'Operation failed. Please check your input.') => {
  const data = err?.response?.data;
  if (!data) return fallback;
  if (typeof data.detail === 'string') return data.detail;
  const firstKey = Object.keys(data)[0];
  if (firstKey) {
    const val = data[firstKey];
    if (Array.isArray(val) && val.length > 0) return `${firstKey}: ${val[0]}`;
    if (typeof val === 'string') return `${firstKey}: ${val}`;
  }
  return fallback;
};

export default api;
