import React, { createContext, useCallback, useContext, useMemo, useState } from 'react';
import type { UserRole } from '../types';

export interface AuthUser {
  name: string;
  email: string;
  avatar: string;
  role: UserRole;
  accessRole: UserRole;
  isPremium: boolean;
  isDebugGuest: boolean;
}

export interface LoginSessionPayload {
  email: string;
  role: UserRole;
  accessRole?: UserRole;
  name?: string;
  avatar?: string;
  imageUrl?: string;
  isPremium?: boolean;
  isDebugGuest?: boolean;
  authToken?: string;
}

export interface AuthContextValue {
  user: AuthUser;
  isAuthenticated: boolean;
  effectiveRole: UserRole;
  login: (session: LoginSessionPayload) => void;
  loginAsDebugGuest: (role?: UserRole) => void;
  logout: () => void;
  updateUser: (patch: Partial<AuthUser>) => void;
  setUser: React.Dispatch<React.SetStateAction<AuthUser>>;
}

const STORAGE_KEYS = [
  'googleLoggedIn',
  'userRole',
  'userEmail',
  'accessRole',
  'userName',
  'userAvatar',
  'userImageUrl',
  'isPremium',
  'isPremiumCached',
  'selectedClass',
  'selectedClassObj',
  'isDebugGuest',
  'authToken',
] as const;

function normalizeRole(raw: string | null | undefined, fallback: UserRole = 'guest'): UserRole {
  const value = (raw || '').toLowerCase();
  if (
    value === 'student' ||
    value === 'teacher' ||
    value === 'admin' ||
    value === 'parent' ||
    value === 'guest'
  ) {
    return value;
  }
  return fallback;
}

export function readStoredAuthUser(): AuthUser {
  try {
    const email = localStorage.getItem('userEmail') || '';
    const role = normalizeRole(localStorage.getItem('userRole'), 'guest');
    const accessRole = normalizeRole(localStorage.getItem('accessRole'), role);
    const avatar =
      localStorage.getItem('userAvatar') || localStorage.getItem('userImageUrl') || '';
    const fallbackName = email ? email.split('@')[0] : 'Guest';
    return {
      name: localStorage.getItem('userName') || fallbackName,
      email,
      avatar,
      role,
      accessRole,
      isPremium: localStorage.getItem('isPremium') === 'true',
      isDebugGuest: localStorage.getItem('isDebugGuest') === 'true',
    };
  } catch {
    return {
      name: 'Guest',
      email: '',
      avatar: '',
      role: 'guest',
      accessRole: 'guest',
      isPremium: false,
      isDebugGuest: false,
    };
  }
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser>(readStoredAuthUser);

  const login = useCallback((session: LoginSessionPayload) => {
    const role = normalizeRole(session.role, 'student');
    const accessRole = normalizeRole(session.accessRole, role);
    const name = session.name || (session.email ? session.email.split('@')[0] : 'User');
    const avatar = session.avatar || session.imageUrl || '';
    const isPremium = Boolean(session.isPremium);
    const isDebugGuest = Boolean(session.isDebugGuest);

    localStorage.setItem('userEmail', session.email);
    localStorage.setItem('userRole', role);
    localStorage.setItem('accessRole', accessRole);
    localStorage.setItem('userName', name);
    if (avatar) {
      localStorage.setItem('userAvatar', avatar);
      localStorage.setItem('userImageUrl', avatar);
    }
    localStorage.setItem('isPremium', isPremium ? 'true' : 'false');
    if (isDebugGuest) {
      localStorage.setItem('isDebugGuest', 'true');
    } else {
      localStorage.removeItem('isDebugGuest');
    }
    if (session.authToken) {
      localStorage.setItem('authToken', session.authToken);
    }

    setUser({
      name,
      email: session.email,
      avatar,
      role,
      accessRole,
      isPremium,
      isDebugGuest,
    });
  }, []);

  const loginAsDebugGuest = useCallback(
    (selectedRole?: UserRole | null) => {
      if (!import.meta.env.DEV) return;
      const guestRole = normalizeRole(selectedRole || 'student', 'student');
      const capitalizedRole = guestRole.charAt(0).toUpperCase() + guestRole.slice(1);
      login({
        email: `guest.${guestRole}@debug.local`,
        role: guestRole,
        accessRole: guestRole,
        name: `Guest ${capitalizedRole}`,
        isPremium: true,
        isDebugGuest: true,
      });
    },
    [login],
  );

  const logout = useCallback(() => {
    for (const key of STORAGE_KEYS) {
      localStorage.removeItem(key);
    }
    setUser({
      name: 'Guest',
      email: '',
      avatar: '',
      role: 'guest',
      accessRole: 'guest',
      isPremium: false,
      isDebugGuest: false,
    });
  }, []);

  const updateUser = useCallback((patch: Partial<AuthUser>) => {
    setUser((prev) => {
      const next: AuthUser = { ...prev, ...patch };
      if (patch.name !== undefined) localStorage.setItem('userName', next.name);
      if (patch.email !== undefined) localStorage.setItem('userEmail', next.email);
      if (patch.role !== undefined) localStorage.setItem('userRole', next.role);
      if (patch.accessRole !== undefined) localStorage.setItem('accessRole', next.accessRole);
      if (patch.avatar !== undefined) {
        localStorage.setItem('userAvatar', next.avatar);
        localStorage.setItem('userImageUrl', next.avatar);
      }
      if (patch.isPremium !== undefined) {
        localStorage.setItem('isPremium', next.isPremium ? 'true' : 'false');
      }
      return next;
    });
  }, []);

  const value = useMemo<AuthContextValue>(() => {
    const isAuthenticated = Boolean(user.email);
    const effectiveRole = user.accessRole !== 'guest' ? user.accessRole : user.role;
    return {
      user,
      isAuthenticated,
      effectiveRole,
      login,
      loginAsDebugGuest,
      logout,
      updateUser,
      setUser,
    };
  }, [user, login, loginAsDebugGuest, logout, updateUser]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return ctx;
}
