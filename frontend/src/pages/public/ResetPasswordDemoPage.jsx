import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { PublicLayout } from '../../components/Layout';
import api, { extractApiError } from '../../services/api';

export default function ResetPasswordDemoPage() {
  const [email, setEmail] = useState('');
  const [demoToken, setDemoToken] = useState('');
  const [tokenInput, setTokenInput] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  const handleRequest = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    try {
      const res = await api.post('/auth/password-reset/request/', { email });
      setMessage(res.data.detail);
      if (res.data.demo_reset_token) {
        setDemoToken(res.data.demo_reset_token);
        setTokenInput(res.data.demo_reset_token);
      }
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleConfirm = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    try {
      const res = await api.post('/auth/password-reset/confirm/', {
        token: tokenInput,
        new_password: newPassword,
        confirm_password: confirmPassword,
      });
      setMessage(res.data.detail);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '44px 20px', maxWidth: 540 }}>
        <div className="card">
          <h1 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Local Password Reset Demo</h1>
          <p style={{ color: 'var(--slate-600)' }}>
            Demonstrates token-based password recovery locally without an external email API.
          </p>

          {error && <div className="alert alert-error">{error}</div>}
          {message && <div className="alert alert-success">{message}</div>}
          {demoToken && (
            <div className="alert alert-info">
              <strong>Local Demo Reset Token:</strong> <code>{demoToken}</code>
            </div>
          )}

          <form onSubmit={handleRequest} style={{ marginBottom: 24 }}>
            <div className="form-group">
              <label className="form-label" htmlFor="rst-email">Registered Email</label>
              <input
                id="rst-email"
                type="email"
                className="form-control"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
              />
            </div>
            <button type="submit" className="btn btn-primary btn-sm">Generate Local Reset Token</button>
          </form>

          <hr style={{ border: 'none', borderTop: '1px solid var(--slate-200)', margin: '20px 0' }} />

          <form onSubmit={handleConfirm}>
            <div className="form-group">
              <label className="form-label" htmlFor="rst-tok">Reset Token</label>
              <input id="rst-tok" className="form-control" required value={tokenInput} onChange={(e) => setTokenInput(e.target.value)} />
            </div>
            <div className="form-group">
              <label className="form-label" htmlFor="rst-pw">New Password</label>
              <input id="rst-pw" type="password" minLength={8} className="form-control" required value={newPassword} onChange={(e) => setNewPassword(e.target.value)} />
            </div>
            <div className="form-group">
              <label className="form-label" htmlFor="rst-cpw">Confirm New Password</label>
              <input id="rst-cpw" type="password" minLength={8} className="form-control" required value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} />
            </div>
            <button type="submit" className="btn btn-teal btn-sm">Confirm Password Reset</button>
          </form>

          <div style={{ marginTop: 16 }}>
            <Link to="/login" style={{ color: 'var(--teal-600)', fontWeight: 600 }}>Back to Login</Link>
          </div>
        </div>
      </div>
    </PublicLayout>
  );
}
