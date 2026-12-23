import React from 'react';
import { describe, expect, it } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { AuthProvider, useAuth } from './AuthContext';
import { ProtectedRoute } from '../routes';

function AuthProbe() {
  const { user, isAuthenticated, login, logout } = useAuth();
  return (
    <div>
      <span data-testid="auth-state">{isAuthenticated ? user.email : 'signed-out'}</span>
      <button
        type="button"
        onClick={() => login({ email: 'student@test.edu', role: 'student', name: 'Alex' })}
      >
        Sign In
      </button>
      <button type="button" onClick={logout}>
        Sign Out
      </button>
    </div>
  );
}

describe('AuthContext & ProtectedRoute', () => {
  it('supports login and logout state transitions cleanly', async () => {
    localStorage.clear();
    render(
      <AuthProvider>
        <AuthProbe />
      </AuthProvider>,
    );

    expect(screen.getByTestId('auth-state')).toHaveTextContent('signed-out');
    fireEvent.click(screen.getByText('Sign In'));
    expect(await screen.findByTestId('auth-state')).toHaveTextContent('student@test.edu');
    expect(localStorage.getItem('userRole')).toBe('student');

    fireEvent.click(screen.getByText('Sign Out'));
    expect(await screen.findByTestId('auth-state')).toHaveTextContent('signed-out');
    expect(localStorage.getItem('userEmail')).toBeNull();
  });

  it('redirects unauthenticated users from ProtectedRoute to /', () => {
    localStorage.clear();
    render(
      <AuthProvider>
        <MemoryRouter initialEntries={['/dashboard/student']}>
          <Routes>
            <Route path="/" element={<div>Login Page</div>} />
            <Route
              path="/dashboard/student"
              element={
                <ProtectedRoute allowedRoles={['student']}>
                  <div>Secret Dashboard</div>
                </ProtectedRoute>
              }
            />
          </Routes>
        </MemoryRouter>
      </AuthProvider>,
    );

    expect(screen.getByText('Login Page')).toBeInTheDocument();
  });
});
