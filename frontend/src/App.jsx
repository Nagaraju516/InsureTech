import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import { ToastProvider } from './context/ToastContext';
import { AdminRoute, CustomerRoute } from './components/ProtectedRoute';

import LandingPage from './pages/public/LandingPage';
import AboutPage from './pages/public/AboutPage';
import CategoriesPage from './pages/public/CategoriesPage';
import PolicyListingPage from './pages/public/PolicyListingPage';
import PolicyDetailsPage from './pages/public/PolicyDetailsPage';
import LoginPage from './pages/public/LoginPage';
import RegisterPage from './pages/public/RegisterPage';
import ResetPasswordDemoPage from './pages/public/ResetPasswordDemoPage';

import CustomerDashboardPage from './pages/customer/CustomerDashboardPage';
import ProfilePage from './pages/customer/ProfilePage';
import MyPoliciesPage from './pages/customer/MyPoliciesPage';
import PremiumCalculatorPage from './pages/customer/PremiumCalculatorPage';
import PaymentHistoryPage from './pages/customer/PaymentHistoryPage';
import SubmitClaimPage from './pages/customer/SubmitClaimPage';
import ClaimTrackingPage from './pages/customer/ClaimTrackingPage';
import NotificationsPage from './pages/customer/NotificationsPage';

import AdminDashboard from './pages/admin/AdminDashboard';
import AdminCustomersPage from './pages/admin/AdminCustomersPage';
import AdminProductsPage from './pages/admin/AdminProductsPage';
import AdminPoliciesPage from './pages/admin/AdminPoliciesPage';
import AdminClaimsPage from './pages/admin/AdminClaimsPage';
import AdminRiskAssessmentPage from './pages/admin/AdminRiskAssessmentPage';
import AdminFraudAlertsPage from './pages/admin/AdminFraudAlertsPage';
import AdminPaymentsPage from './pages/admin/AdminPaymentsPage';
import AdminReportsPage from './pages/admin/AdminReportsPage';
import AdminAuditLogsPage from './pages/admin/AdminAuditLogsPage';

export default function App() {
  return (
    <ToastProvider>
      <AuthProvider>
        <BrowserRouter>
        <Routes>
          {/* Public Routes */}
          <Route path="/" element={<LandingPage />} />
          <Route path="/about" element={<AboutPage />} />
          <Route path="/categories" element={<CategoriesPage />} />
          <Route path="/policies" element={<PolicyListingPage />} />
          <Route path="/policies/:id" element={<PolicyDetailsPage />} />
          <Route path="/calculator" element={<PremiumCalculatorPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />
          <Route path="/reset-password" element={<ResetPasswordDemoPage />} />

          {/* Customer Protected Routes */}
          <Route path="/dashboard" element={<CustomerRoute><CustomerDashboardPage /></CustomerRoute>} />
          <Route path="/profile" element={<CustomerRoute><ProfilePage /></CustomerRoute>} />
          <Route path="/my-policies" element={<CustomerRoute><MyPoliciesPage /></CustomerRoute>} />
          <Route path="/payments" element={<CustomerRoute><PaymentHistoryPage /></CustomerRoute>} />
          <Route path="/claims/new" element={<CustomerRoute><SubmitClaimPage /></CustomerRoute>} />
          <Route path="/submit-claim" element={<CustomerRoute><SubmitClaimPage /></CustomerRoute>} />
          <Route path="/claims" element={<CustomerRoute><ClaimTrackingPage /></CustomerRoute>} />
          <Route path="/notifications" element={<CustomerRoute><NotificationsPage /></CustomerRoute>} />

          {/* Admin Protected Routes */}
          <Route path="/admin/dashboard" element={<AdminRoute><AdminDashboard /></AdminRoute>} />
          <Route path="/admin/customers" element={<AdminRoute><AdminCustomersPage /></AdminRoute>} />
          <Route path="/admin/products" element={<AdminRoute><AdminProductsPage /></AdminRoute>} />
          <Route path="/admin/policies" element={<AdminRoute><AdminPoliciesPage /></AdminRoute>} />
          <Route path="/admin/claims" element={<AdminRoute><AdminClaimsPage /></AdminRoute>} />
          <Route path="/admin/risk" element={<AdminRoute><AdminRiskAssessmentPage /></AdminRoute>} />
          <Route path="/admin/risk-assessments" element={<AdminRoute><AdminRiskAssessmentPage /></AdminRoute>} />
          <Route path="/admin/fraud-alerts" element={<AdminRoute><AdminFraudAlertsPage /></AdminRoute>} />
          <Route path="/admin/payments" element={<AdminRoute><AdminPaymentsPage /></AdminRoute>} />
          <Route path="/admin/reports" element={<AdminRoute><AdminReportsPage /></AdminRoute>} />
          <Route path="/admin/audit-logs" element={<AdminRoute><AdminAuditLogsPage /></AdminRoute>} />

          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
    </ToastProvider>
  );
}
