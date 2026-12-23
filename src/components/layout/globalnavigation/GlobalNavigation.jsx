// GlobalNavigation.jsx — Refactored with Tailwind CSS v4, Lucide icons, and effectiveRole logic

import React, { useEffect, useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { isOnline } from '../../../utils/networkStatus';
import SubscribeModal from '../../SubscribeModal';
import AppIcon from '../../ui/Icon';
import kindredLogo from '../../../assets/images/kindred-logo.png';

// Role-specific planners
import StudentLessonPlanner from '../../student/LessonPlanner';
import TeacherLessonPlanner from '../../teacher/TeacherLessonPlanner';
import AdminLessonPlanner from '../../admin/AdminLessonPlanner';

import IssueReportModal from '../../IssueReportModal';
import useEngagementTracker from '../../../utils/useEngagementTracker';

const GlobalNavigation = ({ user: propUser }) => {
  const navigate = useNavigate();
  const [isConnected, setIsConnected] = useState(false);
  const [user, setUser] = useState(propUser || {});
  const [showLogoutConfirm, setShowLogoutConfirm] = useState(false);
  const [showSubscribeModal, setShowSubscribeModal] = useState(false);
  const [showLessonMenu, setShowLessonMenu] = useState(false);

  // Issue reporting modal state + lightweight recent logs ring
  const [showIssueModal, setShowIssueModal] = useState(false);
  const recentLogsRef = useRef([]);

  // Engagement tracking fires on mount
  useEngagementTracker();

  // ---- Capture logs ----
  useEffect(() => {
    const origLog = console.log;
    const origErr = console.error;
    const push = (type, args) => {
      const entry = `[${new Date().toISOString()}] ${type}: ${Array.from(args).map(String).join(' ')}`;
      recentLogsRef.current.push(entry);
      if (recentLogsRef.current.length > 100) recentLogsRef.current.shift();
    };
    console.log = (...args) => { push('log', args); origLog(...args); };
    console.error = (...args) => { push('error', args); origErr(...args); };
    return () => { console.log = origLog; console.error = origErr; };
  }, []);

  // ---- Initialize user from localStorage if not passed as prop ----
  useEffect(() => {
    if (!propUser) {
      const storedRole = localStorage.getItem('userRole');
      const storedAccessRole = localStorage.getItem('accessRole');
      const imageUrl = localStorage.getItem('userImageUrl');
      const email = localStorage.getItem('userEmail');
      const isPremium = localStorage.getItem('isPremium') === 'true';
      setUser({ role: storedRole, accessRole: storedAccessRole, imageUrl, email, isPremium });
    }
  }, [propUser]);

  // ---- Connectivity checks ----
  useEffect(() => {
    const checkConnectivity = async () => {
      try {
        const online = await isOnline();
        setIsConnected(online);
      } catch (error) {
        console.error('Error checking connectivity:', error);
        setIsConnected(false);
      }
    };

    checkConnectivity();
    const interval = setInterval(checkConnectivity, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('googleLoggedIn');
    localStorage.removeItem('userRole');
    localStorage.removeItem('userEmail');
    localStorage.removeItem('accessRole');
    localStorage.removeItem('userName');
    localStorage.removeItem('userAvatar');
    localStorage.removeItem('userImageUrl');
    localStorage.removeItem('isPremium');
    localStorage.removeItem('isPremiumCached');
    localStorage.removeItem('selectedClass');
    localStorage.removeItem('selectedClassObj');
    localStorage.removeItem('isDebugGuest');
    setShowLogoutConfirm(false);
    setTimeout(() => navigate('/'), 100);
  };

  const toggleLessonMenu = () => {
    setShowLessonMenu((prev) => !prev);
  };

  // ---- Issue Report wiring ----
  const collectExtras = async () => {
    try {
      return {
        role: user?.role || 'unknown',
        accessRole: user?.accessRole || 'unknown',
        emailHint: user?.email ? user.email.replace(/(.{2}).+(@.+)/, '$1***$2') : undefined,
        connectivity: isConnected,
      };
    } catch {
      return { extrasError: true };
    }
  };

  const handleIssueSubmit = async (payload) => {
    const formData = new FormData();
    formData.set(
      'meta',
      new Blob(
        [JSON.stringify({ ...payload, attachments: undefined })],
        { type: 'application/json' }
      )
    );
    for (const f of payload.attachments) formData.append('files', f);

    const res = await fetch('/api/issue-report', { method: 'POST', body: formData });
    if (!res.ok) throw new Error(`Issue report failed with status ${res.status}`);
  };

  // ---- Effective role resolution ----
  const effectiveRole = user?.accessRole || user?.role || 'student';

  return (
    <>
      <nav className="relative z-[100] flex min-h-[60px] items-center justify-between bg-[linear-gradient(135deg,#2c5f66_0%,#3e686f_50%,#4a7480_100%)] px-4 py-3 text-white shadow-md md:px-8">
        <div className="flex flex-none items-center gap-4 md:gap-6">
          <button
            type="button"
            onClick={() => navigate(`/dashboard/${effectiveRole}`)}
            className="flex items-center gap-2 rounded-lg p-1 text-xl font-bold tracking-wide text-white transition hover:-translate-y-0.5 bg-transparent border-0"
          >
            <img
              src={kindredLogo}
              alt="Kindred Logo"
              className="h-8 w-auto rounded object-contain"
            />
            <span className="hidden sm:inline">EDU OS</span>
          </button>

          <div className="hidden sm:flex items-center gap-1.5 rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-medium text-white/95">
            <span
              className={`h-2 w-2 shrink-0 rounded-full ${
                isConnected
                  ? 'bg-emerald-400 shadow-[0_0_6px_rgba(52,211,153,0.75)]'
                  : 'bg-rose-400 shadow-[0_0_6px_rgba(251,113,133,0.75)]'
              }`}
            />
            <span className="whitespace-nowrap">{isConnected ? 'Online' : 'Offline'}</span>
          </div>
        </div>

        <div className="hidden md:flex flex-1 max-w-xs items-center justify-center mx-6">
          <input
            type="text"
            placeholder="Search..."
            aria-label="Search"
            className="w-full max-w-[280px] rounded-full border border-white/25 bg-white/10 px-4 py-1.5 text-sm text-white placeholder:text-white/65 transition focus:border-white/50 focus:bg-white/15 focus:outline-none focus:ring-2 focus:ring-white/20"
          />
        </div>

        <div className="flex flex-none items-center gap-2 md:gap-3">
          <button
            type="button"
            onClick={toggleLessonMenu}
            title="Lesson Planner"
            aria-label="Lesson Planner"
            className={`flex h-10 w-10 items-center justify-center rounded-xl border border-white/25 text-white transition hover:bg-white/25 ${
              showLessonMenu ? 'bg-white/25 border-white/40' : 'bg-white/15'
            }`}
          >
            <AppIcon name="BookOpen" size="sm" />
          </button>

          <button
            type="button"
            onClick={() => setShowIssueModal(true)}
            title="Report an issue"
            aria-label="Report an issue"
            className="flex h-10 w-10 items-center justify-center rounded-xl border border-white/25 bg-white/15 text-white transition hover:bg-white/25"
          >
            <AppIcon name="AlertTriangle" size="sm" />
          </button>

          <button
            type="button"
            onClick={() => navigate('/profile')}
            title="Profile"
            aria-label="Profile"
            className="rounded-full border-2 border-white/35 p-0 transition hover:scale-105 hover:border-white/60 bg-transparent"
          >
            {user?.imageUrl ? (
              <img
                src={user.imageUrl}
                alt="Profile Avatar"
                className="h-9 w-9 rounded-full object-cover"
              />
            ) : (
              <div className="flex h-9 w-9 items-center justify-center rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 text-white">
                <AppIcon name="User" size="sm" />
              </div>
            )}
          </button>

          {!user?.isPremium && (
            <button
              type="button"
              onClick={() => setShowSubscribeModal(true)}
              className="flex items-center gap-1.5 rounded-full bg-gradient-to-br from-indigo-500 to-purple-600 px-3.5 py-2 text-sm font-semibold text-white shadow-sm transition hover:brightness-110 whitespace-nowrap"
            >
              <AppIcon name="Sparkles" size="sm" />
              <span className="hidden sm:inline">Subscribe</span>
            </button>
          )}

          <button
            type="button"
            onClick={() => setShowLogoutConfirm(true)}
            title="Log Out"
            aria-label="Log Out"
            className="flex items-center gap-1.5 rounded-full bg-gradient-to-br from-rose-500 to-red-500 px-3.5 py-2 text-sm font-semibold text-white shadow-sm transition hover:brightness-110 whitespace-nowrap"
          >
            <AppIcon name="LogOut" size="sm" />
            <span className="hidden sm:inline">Log Out</span>
          </button>
        </div>
      </nav>

      {showLessonMenu && (
        <div className="relative z-[90]">
          {effectiveRole === 'student' && (
            <StudentLessonPlanner onClose={() => setShowLessonMenu(false)} />
          )}
          {effectiveRole === 'teacher' && (
            <TeacherLessonPlanner onClose={() => setShowLessonMenu(false)} />
          )}
          {effectiveRole === 'admin' && (
            <AdminLessonPlanner onClose={() => setShowLessonMenu(false)} />
          )}
        </div>
      )}

      {showLogoutConfirm && (
        <div className="fixed inset-0 z-[1000] flex items-center justify-center bg-black/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-sm rounded-2xl bg-white p-6 text-center shadow-2xl space-y-4">
            <h3 className="text-xl font-bold text-slate-900">Confirm Logout</h3>
            <p className="text-sm text-slate-600">Are you sure you want to log out?</p>
            <div className="flex justify-center gap-3 pt-2">
              <button
                type="button"
                onClick={() => setShowLogoutConfirm(false)}
                className="rounded-lg border border-slate-300 bg-white px-5 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50 transition"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleLogout}
                className="rounded-lg bg-gradient-to-br from-rose-500 to-red-500 px-5 py-2.5 text-sm font-semibold text-white hover:brightness-110 transition shadow-sm"
              >
                Log Out
              </button>
            </div>
          </div>
        </div>
      )}

      <SubscribeModal
        isOpen={showSubscribeModal}
        onClose={() => setShowSubscribeModal(false)}
        title="Subscribe to EDU OS"
        user={user}
      >
        <p>Unlock full features, premium tools, and priority support by subscribing.</p>
      </SubscribeModal>

      <IssueReportModal
        open={showIssueModal}
        onClose={() => setShowIssueModal(false)}
        onSubmit={handleIssueSubmit}
        collectExtras={collectExtras}
        recentLogs={recentLogsRef.current}
        defaultSeverity="medium"
      />
    </>
  );
};

export default GlobalNavigation;
