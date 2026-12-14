import React, { createContext, useContext, useEffect, useState } from 'react';
import api from '../services/api';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      const raw = localStorage.getItem('insuretech_user');
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  });
  const [loading, setLoading] = useState(false);

  const persistSession = (payload) => {
    localStorage.setItem('insuretech_access', payload.access);
    localStorage.setItem('insuretech_refresh', payload.refresh);
    localStorage.setItem('insuretech_user', JSON.stringify(payload.user));
    setUser(payload.user);
  };

  const login = async (username, password) => {
    setLoading(true);
    try {
      const res = await api.post('/auth/login/', { username, password });
      persistSession(res.data);
      return res.data.user;
    } finally {
      setLoading(false);
    }
  };

  const register = async (formData) => {
    setLoading(true);
    try {
      const res = await api.post('/auth/register/', formData);
      persistSession(res.data);
      return res.data.user;
    } finally {
      setLoading(false);
    }
  };

  const logout = async () => {
    const refresh = localStorage.getItem('insuretech_refresh');
    try {
      await api.post('/auth/logout/', { refresh });
    } catch {
      // Clear local session regardless
    }
    localStorage.removeItem('insuretech_access');
    localStorage.removeItem('insuretech_refresh');
    localStorage.removeItem('insuretech_user');
    setUser(null);
  };

  useEffect(() => {
    const token = localStorage.getItem('insuretech_access');
    if (token && !user) {
      api
        .get('/auth/me/')
        .then((res) => {
          localStorage.setItem('insuretech_user', JSON.stringify(res.data));
          setUser(res.data);
        })
        .catch(() => {
          localStorage.removeItem('insuretech_access');
        });
    }
  }, [user]);

  return (
    <AuthContext.Provider value={{ user, loading, login, register, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
