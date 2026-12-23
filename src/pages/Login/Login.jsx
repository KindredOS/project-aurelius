// Path: src/pages/Login/Login.jsx
// Function: Handles Login logic
// Version Update: Migrated to Tailwind CSS v4, removed global CSS module leakage, fixed role button contrast.

import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';

import { GoogleOAuthProvider, GoogleLogin } from '@react-oauth/google';
import { handleGoogleSuccess, handleGoogleError } from './googleLoginHelper';

import { preparePasswordForLogin, pbkdf2ClientHash } from '../../utils/encryptionLoginHelper';

import UpdatePasswordModal from '../../components/UpdatePasswordModal';

import { getApiUrl } from '../../api/ApiMaster';
import loginHero from '../../assets/images/Loginalt.png';
import kindredLogo from '../../assets/images/kindred-logo.png';

// Feature flag: Set to true to enable Google Login
const GOOGLE_ENABLED = false;
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || '';

const ROLE_BUTTON_STYLES = {
  student: {
    active: 'bg-emerald-600 text-white ring-2 ring-emerald-300 shadow-sm',
    inactive: 'bg-blue-600 text-white hover:bg-blue-700',
    label: "I'm a Student",
  },
  teacher: {
    active: 'bg-amber-400 text-slate-900 ring-2 ring-amber-200 shadow-sm',
    inactive: 'bg-blue-600 text-white hover:bg-blue-700',
    label: "I'm a Teacher",
  },
  admin: {
    active: 'bg-purple-600 text-white ring-2 ring-purple-300 shadow-sm',
    inactive: 'bg-blue-600 text-white hover:bg-blue-700',
    label: "I'm an Admin",
  },
};

function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState(null);
  const [inviteCode, setInviteCode] = useState('');
  const [upgradeOpen, setUpgradeOpen] = useState(false);
  const [resetOpen, setResetOpen] = useState(false);
  const [upgradeToken, setUpgradeToken] = useState(null);
  const navigate = useNavigate();

  useEffect(() => {
    document.body.classList.add('login-page');
    const isGoogleLoggedIn = localStorage.getItem('googleLoggedIn');
    const storedRole = localStorage.getItem('userRole');

    if (isGoogleLoggedIn && storedRole) {
      alert('Welcome back!');
      navigate(`/dashboard/${storedRole}`);
    }
    return () => {
      document.body.classList.remove('login-page');
    };
  }, [navigate]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!role) {
      alert('Please select a role before logging in.');
      return;
    }

    const loginUrl = `${getApiUrl()}/edu/login`;

    const attemptLogin = async (pwToSend) => {
      return fetch(loginUrl, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email,
          password: pwToSend,
          role,
          accessRole: role,
          inviteCode: role === 'student' ? inviteCode : undefined,
        }),
      });
    };

    try {
      const { passwordToSend } = await preparePasswordForLogin({ email, password });
      let res = await attemptLogin(passwordToSend);

      if (res.status === 401) {
        const fallback = await attemptLogin(password);
        if (fallback.ok) {
          const data = await fallback.json();
          localStorage.setItem('userRole', data.role);
          localStorage.setItem('userEmail', data.email);
          localStorage.setItem('accessRole', data.accessRole || data.role);
          setUpgradeToken(data.upgradeToken || null);
          setUpgradeOpen(true);
          return;
        } else {
          const err = await res.json().catch(() => ({}));
          throw new Error(err.detail || 'Invalid credentials');
        }
      }

      if (!res.ok) {
        const errorData = await res.json().catch(() => ({}));
        throw new Error(errorData.detail || `Login failed (${res.status})`);
      }

      const data = await res.json();
      localStorage.setItem('userRole', data.role);
      localStorage.setItem('userEmail', data.email);
      localStorage.setItem('accessRole', data.accessRole || data.role);

      if (data.needsPasswordUpgrade) {
        setUpgradeToken(data.upgradeToken || null);
        setUpgradeOpen(true);
        return;
      }

      const dashboardRole = data.accessRole || data.role;
      navigate(`/dashboard/${dashboardRole}`);
    } catch (error) {
      console.error('Login error:', error);
      alert(error.message || 'Login failed.');
    }
  };

  const handleNewUserClick = () => navigate('/onboarding');

  const handleDebugGuestLogin = () => {
    if (!import.meta.env.DEV) return;
    const guestRole = role || 'student';
    const capitalizedRole = guestRole.charAt(0).toUpperCase() + guestRole.slice(1);
    localStorage.setItem('userRole', guestRole);
    localStorage.setItem('accessRole', guestRole);
    localStorage.setItem('userEmail', `guest.${guestRole}@debug.local`);
    localStorage.setItem('userName', `Guest ${capitalizedRole}`);
    localStorage.setItem('isPremium', 'true');
    localStorage.setItem('isDebugGuest', 'true');
    navigate(`/dashboard/${guestRole}`);
  };

  const handleSubmitUpgrade = async (newPassword) => {
    try {
      const passwordToSend = await pbkdf2ClientHash(email, newPassword);
      const res = await fetch(`${getApiUrl()}/edu/upgrade-password`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          email,
          newPassword: passwordToSend,
          token: upgradeToken || undefined,
        }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || 'Password upgrade failed');
      }
      setUpgradeOpen(false);
      const dashboardRole = localStorage.getItem('accessRole') || localStorage.getItem('userRole');
      navigate(`/dashboard/${dashboardRole}`);
    } catch (e) {
      alert(e.message || 'Password upgrade failed.');
    }
  };

  const handleSubmitReset = async (emailForReset) => {
    try {
      const res = await fetch(`${getApiUrl()}/edu/request-password-reset`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: emailForReset }),
      });
      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || 'Unable to send reset email');
      }
      setResetOpen(false);
      alert('If an account exists for that email, a reset link has been sent.');
    } catch (e) {
      alert(e.message || 'Unable to send reset email.');
    }
  };

  const renderLoginPage = () => (
    <div className="min-h-screen w-full flex bg-slate-100">
      <div className="flex-1 flex items-center justify-center p-6 bg-gradient-to-br from-slate-100 via-white to-teal-50">
        <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white/95 p-8 shadow-xl space-y-5">
          <div className="flex items-center gap-3">
            <img
              src={kindredLogo}
              alt="Kindred Logo"
              className="h-9 w-9 rounded-lg object-contain"
            />
            <div>
              <h1 className="text-2xl font-bold tracking-tight text-slate-900 leading-tight">
                Login
              </h1>
              <p className="text-xs font-medium uppercase tracking-wider text-teal-700">
                EDU OS
              </p>
            </div>
          </div>

          {import.meta.env.DEV && (
            <div className="rounded-md bg-slate-100 px-2.5 py-1.5 font-mono text-[11px] text-slate-600">
              Debug: API URL = {getApiUrl()}, Mode = {import.meta.env.VITE_MODE || 'LOCAL'}
            </div>
          )}

          <button
            type="button"
            onClick={handleNewUserClick}
            className="w-full rounded-lg bg-cyan-600 px-4 py-3 text-sm font-semibold text-white hover:bg-cyan-700 transition shadow-xs"
          >
            New User? Start Onboarding Here
          </button>

          <div className="space-y-2">
            <label className="block text-sm font-medium text-slate-700">
              Select Role:
            </label>
            <div className="grid grid-cols-3 gap-2">
              {(['student', 'teacher', 'admin']).map((roleKey) => {
                const isSelected = role === roleKey;
                const config = ROLE_BUTTON_STYLES[roleKey];
                return (
                  <button
                    key={roleKey}
                    type="button"
                    onClick={() => setRole(roleKey)}
                    className={`rounded-lg px-2 py-2.5 text-xs sm:text-sm font-semibold transition whitespace-nowrap ${
                      isSelected ? config.active : config.inactive
                    }`}
                  >
                    {config.label}
                  </button>
                );
              })}
            </div>
          </div>

          {role === 'student' && (
            <div className="space-y-1.5">
              <label htmlFor="invite" className="block text-sm font-medium text-slate-700">
                Invite Code (Optional):
              </label>
              <input
                type="text"
                id="invite"
                value={inviteCode}
                onChange={(e) => setInviteCode(e.target.value)}
                placeholder="Enter invite code to connect with teacher/parent"
                className="w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
              />
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="space-y-1.5">
              <label htmlFor="email" className="block text-sm font-medium text-slate-700">
                Email:
              </label>
              <input
                type="email"
                id="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="you@school.edu"
                required
                className="w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
              />
            </div>
            <div className="space-y-1.5">
              <label htmlFor="password" className="block text-sm font-medium text-slate-700">
                Password:
              </label>
              <input
                type="password"
                id="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Enter your password"
                required
                className="w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2.5 text-sm text-slate-900 placeholder:text-slate-400 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-500/20"
              />
            </div>
            <button
              type="submit"
              className="w-full rounded-lg bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-blue-700 transition shadow-xs"
            >
              Login
            </button>
          </form>

          <div className="flex items-center justify-between pt-1">
            <button
              type="button"
              onClick={() => setResetOpen(true)}
              className="text-sm font-medium text-blue-600 hover:text-blue-700 hover:underline transition bg-transparent border-0 p-0"
            >
              Forgot password?
            </button>
          </div>

          {import.meta.env.DEV && (
            <button
              type="button"
              onClick={handleDebugGuestLogin}
              className="w-full rounded-lg border border-dashed border-amber-500 bg-amber-50 px-4 py-2.5 text-sm font-semibold text-amber-800 hover:bg-amber-100 transition"
            >
              Debug: Guest Login ({role ? role.charAt(0).toUpperCase() + role.slice(1) : 'Student'})
            </button>
          )}

          {/* Google Login Block */}
          {GOOGLE_ENABLED && GOOGLE_CLIENT_ID && role && (
            <div className="pt-2 space-y-2">
              <p className="text-xs text-slate-500">
                Sign in with Google as {role}
              </p>
              <GoogleLogin
                onSuccess={(response) =>
                  handleGoogleSuccess({
                    response,
                    role,
                    inviteCode,
                    setUpgradeToken,
                    setUpgradeOpen,
                    navigate,
                  })
                }
                onError={handleGoogleError}
              />
            </div>
          )}
        </div>
      </div>

      <div
        className="hidden lg:block lg:flex-1 min-h-screen bg-cover bg-center"
        style={{ backgroundImage: `url(${loginHero})` }}
        aria-hidden="true"
      />

      <UpdatePasswordModal
        open={upgradeOpen}
        mode="upgrade"
        onCancel={() => setUpgradeOpen(false)}
        onSubmit={handleSubmitUpgrade}
      />
      <UpdatePasswordModal
        open={resetOpen}
        mode="reset"
        emailPrefill={email}
        onCancel={() => setResetOpen(false)}
        onSubmit={handleSubmitReset}
      />
    </div>
  );

  return GOOGLE_ENABLED ? (
    <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID || 'YOUR_GOOGLE_CLIENT_ID_HERE'}>
      {renderLoginPage()}
    </GoogleOAuthProvider>
  ) : (
    renderLoginPage()
  );
}

export default Login;
