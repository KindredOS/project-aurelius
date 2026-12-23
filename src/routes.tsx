import React, { Suspense, lazy } from 'react';
import { Navigate, Route, Routes, useLocation, useParams } from 'react-router-dom';
import type { SubjectId, UserRole } from './types';
import { SUBJECT_IDS } from './config/subjects';
import { useAuth } from './context/AuthContext';
import Login from './pages/Login/Login';
import Layout from './components/layout/Layout';

const Onboarding = lazy(() => import('./pages/Login/Onboarding'));
const UserProfile = lazy(() => import('./pages/UserProfile/UserProfile'));
const DashboardTeacher = lazy(() => import('./pages/Dashboard/DashboardTeacher'));
const DashboardStudent = lazy(() => import('./pages/Dashboard/DashboardStudent'));
const DashboardAdmin = lazy(() => import('./pages/Dashboard/DashboardAdmin'));
const SubjectDashboard = lazy(() => import('./pages/Dashboard/SubjectDashboard'));

function RouteFallback() {
  return (
    <div className="flex min-h-[60vh] items-center justify-center p-6 text-sm font-medium text-slate-500">
      Loading...
    </div>
  );
}

interface ProtectedRouteProps {
  allowedRoles?: UserRole[];
  children: React.ReactElement;
}

export function ProtectedRoute({ allowedRoles, children }: ProtectedRouteProps) {
  const { isAuthenticated, user, effectiveRole } = useAuth();

  if (!isAuthenticated) {
    return <Navigate to="/" replace />;
  }

  if (allowedRoles && allowedRoles.length > 0) {
    const isAuthorized =
      allowedRoles.includes(effectiveRole) || allowedRoles.includes(user.role);
    if (!isAuthorized) {
      const target = effectiveRole !== 'guest' ? `/dashboard/${effectiveRole}` : '/';
      return <Navigate to={target} replace />;
    }
  }

  return children;
}

function SubjectRouteAlias() {
  const { subject } = useParams<{ subject: string }>();
  const normalized = (subject || '').toLowerCase() as SubjectId;
  if (!SUBJECT_IDS.includes(normalized)) {
    return <Navigate to="/dashboard/student" replace />;
  }
  return <SubjectDashboard subject={normalized} />;
}

const LEGACY_SUBJECT_ROUTES: Array<{ path: string; subject: SubjectId }> = [
  { path: '/page/Dashboard/student/ScienceDash', subject: 'science' },
  { path: '/page/Dashboard/student/TechnologyDash', subject: 'technology' },
  { path: '/page/Dashboard/student/EngineeringDash', subject: 'engineering' },
  { path: '/page/Dashboard/student/ArtsDash', subject: 'arts' },
  { path: '/page/Dashboard/student/MathDash', subject: 'math' },
  { path: '/page/Dashboard/student/LifestyleDash', subject: 'lifestyle' },
];

export function AppRoutes() {
  const location = useLocation();
  const { user, setUser } = useAuth();
  const hideLayout = location.pathname === '/' || location.pathname === '/onboarding';

  if (hideLayout) {
    return (
      <Suspense fallback={<RouteFallback />}>
        <Routes>
          <Route path="/" element={<Login />} />
          <Route path="/onboarding" element={<Onboarding />} />
        </Routes>
      </Suspense>
    );
  }

  return (
    <Layout showNavigation={true}>
      <Suspense fallback={<RouteFallback />}>
        <Routes>
          <Route
            path="/profile"
            element={
              <ProtectedRoute>
                <UserProfile user={user} setUser={setUser} />
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/teacher"
            element={
              <ProtectedRoute allowedRoles={['teacher', 'admin']}>
                <DashboardTeacher />
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/student"
            element={
              <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                <DashboardStudent />
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/student/:subject"
            element={
              <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                <SubjectRouteAlias />
              </ProtectedRoute>
            }
          />
          <Route
            path="/dashboard/admin"
            element={
              <ProtectedRoute allowedRoles={['admin']}>
                <DashboardAdmin />
              </ProtectedRoute>
            }
          />

          {LEGACY_SUBJECT_ROUTES.map(({ path, subject }) => (
            <Route
              key={path}
              path={path}
              element={
                <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                  <SubjectDashboard subject={subject} />
                </ProtectedRoute>
              }
            />
          ))}

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Suspense>
    </Layout>
  );
}

export default AppRoutes;
