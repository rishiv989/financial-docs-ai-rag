import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000',
});

// Deep inject JWT auth headers securely out across globally attached node hooks
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export default api;
