// Path: src/routes.js
// Focus: Central Routing for Learning OS App
// Version Update: Removed the unused use effect removed

// Import necessary modules for routing
import React, { useState } from 'react'; 
import { Routes, Route, useLocation, Navigate } from 'react-router-dom';

// Import Core pages
import Login from './pages/Login/Login';
import Onboarding from './pages/Login/Onboarding';
import UserProfile from './pages/UserProfile/UserProfile';

// Role Dependant Dashboards
import DashboardTeacher from './pages/Dashboard/DashboardTeacher';
import DashboardStudent from './pages/Dashboard/DashboardStudent';
import DashboardAdmin from './pages/Dashboard/DashboardAdmin';

// Import Feature Subpages
import ScienceDash from './pages/Dashboard/student/ScienceDash';
import TechnologyDash from './pages/Dashboard/student/TechnologyDash';
import EngineeringDash from './pages/Dashboard/student/EngineeringDash';
import ArtsDash from './pages/Dashboard/student/ArtsDash';
import MathDash from './pages/Dashboard/student/MathDash';
import LifestyleDash from './pages/Dashboard/student/LifestyleDash';

// Optional layout wrapper
import Layout from './components/layout/Layout';

// Function to safely read stored user state
function getInitialUser() {
  const email = localStorage.getItem('userEmail');
  const role = localStorage.getItem('accessRole') || localStorage.getItem('userRole') || 'guest';
  return {
    name: localStorage.getItem('userName') || (email ? email.split('@')[0] : 'Guest'),
    email: email || 'guest@example.com',
    avatar: localStorage.getItem('userAvatar') || localStorage.getItem('userImageUrl') || '',
    role,
  };
}

// Route guard checking localStorage auth and role authorization
function ProtectedRoute({ allowedRoles, children }) {
  const email = localStorage.getItem('userEmail');
  const role = (localStorage.getItem('userRole') || '').toLowerCase();
  const accessRole = (localStorage.getItem('accessRole') || '').toLowerCase();

  if (!email) {
    return <Navigate to="/" replace />;
  }

  const effectiveRole = accessRole || role;

  if (allowedRoles && allowedRoles.length > 0) {
    const isAuthorized =
      allowedRoles.includes(effectiveRole) || allowedRoles.includes(role);
    if (!isAuthorized) {
      return <Navigate to={effectiveRole ? `/dashboard/${effectiveRole}` : '/'} replace />;
    }
  }

  return children;
}

// Function for AppRoutes
function AppRoutes() {
  const location = useLocation();
  const noLayoutRoutes = ['/', '/onboarding'];
  const hideLayout = noLayoutRoutes.includes(location.pathname);

  const [user, setUser] = useState(getInitialUser);

  return (
    hideLayout ? (
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/onboarding" element={<Onboarding />} />
      </Routes>
    ) : (
      <Layout showNavigation={true}>
        {/* Active Routes */}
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
            path="/dashboard/admin"
            element={
              <ProtectedRoute allowedRoles={['admin']}>
                <DashboardAdmin />
              </ProtectedRoute>
            }
          />

          {/* Student subpages */}
          <Route
            path="/page/Dashboard/student/ScienceDash"
            element={
              <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                <ScienceDash />
              </ProtectedRoute>
            }
          />
          <Route
            path="/page/Dashboard/student/TechnologyDash"
            element={
              <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                <TechnologyDash />
              </ProtectedRoute>
            }
          />
          <Route
            path="/page/Dashboard/student/EngineeringDash"
            element={
              <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                <EngineeringDash />
              </ProtectedRoute>
            }
          />
          <Route
            path="/page/Dashboard/student/ArtsDash"
            element={
              <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                <ArtsDash />
              </ProtectedRoute>
            }
          />
          <Route
            path="/page/Dashboard/student/MathDash"
            element={
              <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                <MathDash />
              </ProtectedRoute>
            }
          />
          <Route
            path="/page/Dashboard/student/LifestyleDash"
            element={
              <ProtectedRoute allowedRoles={['student', 'teacher', 'admin']}>
                <LifestyleDash />
              </ProtectedRoute>
            }
          />

          {/* Fallback for unknown routes */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </Layout>
    )
  );
}

export default AppRoutes;