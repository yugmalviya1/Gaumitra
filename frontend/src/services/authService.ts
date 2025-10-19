import { User, LoginCredentials, RegisterData } from '../types/auth';

const CURRENT_USER_KEY = 'gaumitra_current_user';
const API_BASE = '/api';

// Helpers
const saveCurrentUser = (user: User) => {
  localStorage.setItem(CURRENT_USER_KEY, JSON.stringify(user));
};

export const clearCurrentUser = () => {
  localStorage.removeItem(CURRENT_USER_KEY);
};

const parseUser = (raw: any): User => ({
  id: String(raw.id),
  email: String(raw.email || ''),
  name: String(raw.name || ''),
  phone: raw.phone ? String(raw.phone) : undefined,
  createdAt: raw.createdAt ? new Date(raw.createdAt) : new Date()
});

export const getCurrentUser = async (): Promise<User | null> => {
  // Try server session first
  try {
    const res = await fetch(`${API_BASE}/me`, { credentials: 'include' });
    if (res.ok) {
      const data = await res.json();
      if (data.authenticated && data.user) {
        const user = parseUser(data.user);
        saveCurrentUser(user);
        return user;
      }
    }
  } catch (_) {
    // ignore network errors; fallback to local cache
  }
  // Fallback to local cache
  const cached = localStorage.getItem(CURRENT_USER_KEY);
  return cached ? JSON.parse(cached) : null;
};

export const register = async (userData: RegisterData): Promise<User> => {
  if (userData.password !== userData.confirmPassword) {
    throw new Error('Passwords do not match');
  }
  const res = await fetch(`${API_BASE}/register`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      name: userData.name,
      email: userData.email,
      phone: userData.phone,
      password: userData.password,
    }),
  });
  const data = await res.json();
  if (!res.ok || !data.success) {
    throw new Error(data.error || 'Registration failed');
  }
  const user = parseUser(data.user);
  saveCurrentUser(user);
  return user;
};

export const login = async (credentials: LoginCredentials): Promise<User> => {
  const res = await fetch(`${API_BASE}/login`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'include',
    body: JSON.stringify({
      email: credentials.email,
      password: credentials.password,
    }),
  });
  const data = await res.json();
  if (!res.ok || !data.success) {
    throw new Error(data.error || 'Invalid email or password');
  }
  const user = parseUser(data.user);
  saveCurrentUser(user);
  return user;
};

export const logout = async (): Promise<void> => {
  try {
    await fetch(`${API_BASE}/logout`, { method: 'POST', credentials: 'include' });
  } catch (_) {
    // ignore
  }
  clearCurrentUser();
};

export const isAuthenticated = async (): Promise<boolean> => {
  const user = await getCurrentUser();
  return user !== null;
};
