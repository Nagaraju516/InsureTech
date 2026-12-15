import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff } from 'lucide-react';
import { PublicLayout } from '../../components/Layout';
import { useAuth } from '../../context/AuthContext';
import { extractApiError } from '../../services/api';

export default function LoginPage() {
  const { login, loading } = useAuth();
  const navigate = useNavigate();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const user = await login(username, password);
      navigate(user.role === 'ADMIN' ? '/admin/dashboard' : '/dashboard');
    } catch (err) {
      setError(extractApiError(err, 'Invalid username/email or password.'));
    }
  };

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '48px 20px', maxWidth: 480 }}>
        <div className="card">
          <h1 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Sign In to InsureTech</h1>
          <p style={{ color: 'var(--slate-600)', marginBottom: 20 }}>
            Access your Customer Portal or Administrator Console using your local account credentials.
          </p>

          {error && <div className="alert alert-error">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label" htmlFor="login-username">
                Username or Email
              </label>
              <input
                id="login-username"
                type="text"
                className="form-control"
                required
                value={username}
                onChange={(e) => setUsername(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="login-password">
                Password
              </label>
              <div style={{ position: 'relative' }}>
                <input
                  id="login-password"
                  type={showPassword ? 'text' : 'password'}
                  className="form-control"
                  style={{ paddingRight: 42 }}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
                <button
                  type="button"
                  onClick={() => setShowPassword((prev) => !prev)}
                  aria-label={showPassword ? 'Hide password' : 'Show password'}
                  style={{
                    position: 'absolute',
                    right: 10,
                    top: '50%',
                    transform: 'translateY(-50%)',
                    background: 'transparent',
                    border: 'none',
                    cursor: 'pointer',
                    color: 'var(--slate-600)',
                    display: 'grid',
                    placeItems: 'center',
                  }}
                >
                  {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
            </div>

            <button type="submit" className="btn btn-primary" style={{ width: '100%' }} disabled={loading}>
              {loading ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          <div style={{ marginTop: 16, display: 'flex', justifyContent: 'space-between', fontSize: '0.88rem' }}>
            <Link to="/reset-password" style={{ color: 'var(--teal-600)', fontWeight: 600 }}>
              Forgot Password (Local Demo)?
            </Link>
            <Link to="/register" style={{ color: 'var(--navy-900)', fontWeight: 600 }}>
              Create Customer Account
            </Link>
          </div>

          <div className="alert alert-info" style={{ marginTop: 18, marginBottom: 0, fontSize: '0.82rem' }}>
            <strong>Seeded Local Dev Accounts:</strong>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 6, gap: 8 }}>
              <span>Customer: <code>customer_demo</code></span>
              <button
                type="button"
                className="btn btn-outline btn-sm"
                onClick={() => {
                  setUsername('customer_demo');
                  setPassword('InsureUser#2026');
                }}
              >
                Fill Customer
              </button>
            </div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginTop: 6, gap: 8 }}>
              <span>Admin: <code>admin_demo</code></span>
              <button
                type="button"
                className="btn btn-outline btn-sm"
                onClick={() => {
                  setUsername('admin_demo');
                  setPassword('InsureAdmin#2026');
                }}
              >
                Fill Admin
              </button>
            </div>
          </div>
        </div>
      </div>
    </PublicLayout>
  );
}
