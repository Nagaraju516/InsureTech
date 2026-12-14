import React from 'react';
import { NavLink } from 'react-router-dom';
import {
  Activity,
  AlertTriangle,
  Bell,
  Calculator,
  CreditCard,
  FileCheck,
  FileText,
  LayoutDashboard,
  Package,
  ScrollText,
  Shield,
  User,
  Users,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';

const CUSTOMER_LINKS = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/profile', label: 'My Profile', icon: User },
  { to: '/my-policies', label: 'My Policies', icon: Shield },
  { to: '/calculator', label: 'Premium Calculator', icon: Calculator },
  { to: '/payments', label: 'Payment History', icon: CreditCard },
  { to: '/claims/new', label: 'Submit Claim', icon: FileCheck },
  { to: '/claims', label: 'Claim Tracking', icon: FileText },
  { to: '/notifications', label: 'Notifications', icon: Bell },
];

const ADMIN_LINKS = [
  { to: '/admin/dashboard', label: 'Admin Dashboard', icon: LayoutDashboard },
  { to: '/admin/customers', label: 'Customers', icon: Users },
  { to: '/admin/products', label: 'Products', icon: Package },
  { to: '/admin/policies', label: 'Policies', icon: Shield },
  { to: '/admin/claims', label: 'Claim Review', icon: FileCheck },
  { to: '/admin/risk', label: 'AI Risk Assessment', icon: Activity },
  { to: '/admin/fraud-alerts', label: 'Fraud Alerts', icon: AlertTriangle },
  { to: '/admin/payments', label: 'Payments', icon: CreditCard },
  { to: '/admin/reports', label: 'Reports & Ratings', icon: FileText },
  { to: '/admin/audit-logs', label: 'Audit Logs', icon: ScrollText },
];

export default function PortalLayout({ children }) {
  const { user } = useAuth();
  const links = user?.role === 'ADMIN' ? ADMIN_LINKS : CUSTOMER_LINKS;

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div style={{ padding: '4px 10px 14px', fontSize: '0.78rem', fontWeight: 700, color: 'var(--slate-400)', textTransform: 'uppercase' }}>
          {user?.role === 'ADMIN' ? 'Administrator Console' : 'Customer Portal'}
        </div>
        {links.map(({ to, label, icon: Icon }) => (
          <NavLink key={to} to={to} className="sidebar-link" end={to === '/claims'}>
            <Icon size={17} />
            <span>{label}</span>
          </NavLink>
        ))}
      </aside>
      <main className="main-content">{children}</main>
    </div>
  );
}
