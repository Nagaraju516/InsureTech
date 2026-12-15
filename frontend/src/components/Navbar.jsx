import React, { useEffect, useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import { Bell, LogOut, ShieldCheck } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';

export function Navbar({ unreadCount: propUnread }) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const [fetchedUnread, setFetchedUnread] = useState(0);

  useEffect(() => {
    if (propUnread === undefined && user?.role === 'CUSTOMER') {
      api
        .get('/notifications/unread-count/')
        .then((res) => setFetchedUnread(res.data?.unread_count || 0))
        .catch(() => {});
    }
  }, [propUnread, user]);

  const unreadCount = propUnread !== undefined ? propUnread : fetchedUnread;

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  return (
    <header className="navbar">
      <div className="container navbar-inner">
        <Link to="/" className="brand" aria-label="InsureTech Home">
          <span className="brand-badge">
            <ShieldCheck size={20} />
          </span>
          <span>InsureTech</span>
        </Link>

        <nav className="nav-links" aria-label="Primary Navigation">
          <NavLink to="/categories" className="nav-link">
            Categories
          </NavLink>
          <NavLink to="/policies" className="nav-link">
            Policies
          </NavLink>
          <NavLink to="/calculator" className="nav-link">
            Calculator
          </NavLink>
          <NavLink to="/about" className="nav-link">
            About
          </NavLink>

          {!user ? (
            <>
              <NavLink to="/login" className="nav-link">
                Login
              </NavLink>
              <Link to="/register" className="btn btn-teal btn-sm">
                Get Started
              </Link>
            </>
          ) : (
            <>
              {user.role === 'ADMIN' ? (
                <NavLink to="/admin/dashboard" className="nav-link">
                  Admin Console
                </NavLink>
              ) : (
                <>
                  <NavLink to="/dashboard" className="nav-link">
                    Dashboard
                  </NavLink>
                  <NavLink
                    to="/notifications"
                    className="nav-link"
                    style={{ position: 'relative' }}
                    aria-label={`Notifications (${unreadCount} unread)`}
                  >
                    <Bell size={16} style={{ verticalAlign: 'middle' }} aria-hidden="true" />
                    {unreadCount > 0 && (
                      <span
                        className="badge badge-teal"
                        aria-hidden="true"
                        style={{ marginLeft: 6, background: '#14b8a6', color: '#071326' }}
                      >
                        {unreadCount}
                      </span>
                    )}
                  </NavLink>
                </>
              )}
              <button type="button" className="btn btn-outline btn-sm" onClick={handleLogout}>
                <LogOut size={15} />
                Logout
              </button>
            </>
          )}
        </nav>
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="footer">
      <div className="container" style={{ display: 'flex', justifyContent: 'space-between', flexWrap: 'wrap', gap: 16 }}>
        <div>
          <strong style={{ color: '#fff' }}>InsureTech – Intelligent Insurance Management Platform</strong>
          <div style={{ marginTop: 4 }}>
            Local-first FinTech platform · Zero external API keys · Simulated cash-free payments · Advisory AI/ML.
          </div>
        </div>
        <div>
          Illustrative demonstration quotes &amp; risk scores only. Final claim decisions require authorized human review.
        </div>
      </div>
    </footer>
  );
}

export default Navbar;
