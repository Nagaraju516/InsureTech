import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Eye, EyeOff } from 'lucide-react';
import { PublicLayout } from '../../components/Layout';
import { useAuth } from '../../context/AuthContext';
import { extractApiError } from '../../services/api';

export default function RegisterPage() {
  const { register, loading } = useAuth();
  const navigate = useNavigate();
  const [error, setError] = useState('');
  const [showPasswords, setShowPasswords] = useState(false);
  const [form, setForm] = useState({
    username: '',
    email: '',
    first_name: '',
    last_name: '',
    phone: '',
    date_of_birth: '',
    city: '',
    state: '',
    password: '',
    confirm_password: '',
  });

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (form.password !== form.confirm_password) {
      setError('Passwords do not match.');
      return;
    }
    try {
      await register({
        ...form,
        date_of_birth: form.date_of_birth || null,
      });
      navigate('/dashboard');
    } catch (err) {
      setError(extractApiError(err, 'Registration failed. Please verify your details.'));
    }
  };

  return (
    <PublicLayout>
      <div className="container" style={{ padding: '40px 20px', maxWidth: 660 }}>
        <div className="card">
          <h1 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Create Customer Account</h1>
          <p style={{ color: 'var(--slate-600)' }}>
            Register to purchase policies, simulate payments, calculate premiums, and track claims.
          </p>

          {error && <div className="alert alert-error">{error}</div>}

          <form onSubmit={handleSubmit}>
            <div className="grid-2">
              <div className="form-group">
                <label className="form-label" htmlFor="reg-fn">First Name *</label>
                <input id="reg-fn" className="form-control" required value={form.first_name} onChange={(e) => setForm({ ...form, first_name: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="reg-ln">Last Name *</label>
                <input id="reg-ln" className="form-control" required value={form.last_name} onChange={(e) => setForm({ ...form, last_name: e.target.value })} />
              </div>
            </div>

            <div className="grid-2">
              <div className="form-group">
                <label className="form-label" htmlFor="reg-user">Username *</label>
                <input id="reg-user" className="form-control" required value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="reg-email">Email *</label>
                <input id="reg-email" type="email" className="form-control" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
              </div>
            </div>

            <div className="grid-3">
              <div className="form-group">
                <label className="form-label" htmlFor="reg-phone">Phone</label>
                <input id="reg-phone" className="form-control" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="reg-dob">Date of Birth</label>
                <input id="reg-dob" type="date" className="form-control" value={form.date_of_birth} onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="reg-city">City</label>
                <input id="reg-city" className="form-control" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} />
              </div>
            </div>

            <div style={{ display: 'flex', justifyContent: 'flex-end', marginBottom: 6 }}>
              <button
                type="button"
                className="btn btn-outline btn-sm"
                onClick={() => setShowPasswords((prev) => !prev)}
                aria-label={showPasswords ? 'Hide passwords' : 'Show passwords'}
              >
                {showPasswords ? <EyeOff size={14} /> : <Eye size={14} />}
                {showPasswords ? 'Hide Passwords' : 'Show Passwords'}
              </button>
            </div>
            <div className="grid-2">
              <div className="form-group">
                <label className="form-label" htmlFor="reg-pw">Password (min 8 chars) *</label>
                <input id="reg-pw" type={showPasswords ? 'text' : 'password'} minLength={8} className="form-control" required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
                {form.password && (
                  <div style={{ fontSize: '0.78rem', marginTop: 4, color: form.password.length >= 12 && /[^A-Za-z0-9]/.test(form.password) ? 'var(--success)' : form.password.length >= 8 ? 'var(--warning)' : 'var(--danger)' }}>
                    Strength: {form.password.length >= 12 && /[^A-Za-z0-9]/.test(form.password) ? 'Strong' : form.password.length >= 8 ? 'Moderate' : 'Too short'}
                  </div>
                )}
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="reg-cpw">Confirm Password *</label>
                <input id="reg-cpw" type={showPasswords ? 'text' : 'password'} minLength={8} className="form-control" required value={form.confirm_password} onChange={(e) => setForm({ ...form, confirm_password: e.target.value })} />
                {form.confirm_password && (
                  <div style={{ fontSize: '0.78rem', marginTop: 4, color: form.password === form.confirm_password ? 'var(--success)' : 'var(--danger)' }}>
                    {form.password === form.confirm_password ? 'Passwords match' : 'Passwords do not match'}
                  </div>
                )}
              </div>
            </div>

            <button type="submit" className="btn btn-teal" style={{ width: '100%' }} disabled={loading}>
              {loading ? 'Creating Account...' : 'Register Customer Account'}
            </button>
          </form>

          <p style={{ marginTop: 16, marginBottom: 0, textAlign: 'center', fontSize: '0.9rem' }}>
            Already registered? <Link to="/login" style={{ color: 'var(--teal-600)', fontWeight: 600 }}>Sign In</Link>
          </p>
        </div>
      </div>
    </PublicLayout>
  );
}
