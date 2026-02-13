/**
 * API Service for CodeChat Frontend
 * 
 * Handles all HTTP requests to the backend API
 * Includes authentication, repository management, and query endpoints
 */

import axios from 'axios';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

// Create axios instance with default config
const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Authentication API
export const authAPI = {
  register: (username, password) =>
    api.post('/auth/register', { username, password }),
  
  login: (username, password) =>
    api.post('/auth/login', { username, password }),
};

// Repository API
export const repositoryAPI = {
  ingest: (repo_url) =>
    api.post('/repository/ingest', { repo_url }),
  
  list: () =>
    api.get('/repository/list'),
  
  getStatus: (repo_id) =>
    api.get(`/repository/${repo_id}/status`),
};

// Query API
export const queryAPI = {
  ask: (repo_id, query) =>
    api.post('/query', { repo_id, query }),
  
  getHistory: (repo_id) =>
    api.get(`/query/history/${repo_id}`),
};

export default api;
