import React, { useEffect, useState } from 'react';
import { PortalLayout } from '../../components/Layout';
import api, { extractApiError } from '../../services/api';

export default function ProfilePage() {
  const [form, setForm] = useState(null);
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [pwForm, setPwForm] = useState({ current_password: '', new_password: '', confirm_password: '' });

  useEffect(() => {
    api.get('/customers/me/').then((res) => setForm(res.data));
  }, []);

  const update = (key) => (e) => setForm({ ...form, [key]: e.target.value });

  const handleSaveProfile = async (e) => {
    e.preventDefault();
    setMessage('');
    setError('');
    try {
      const payload = {
        first_name: form.first_name,
        last_name: form.last_name,
        phone: form.phone,
        date_of_birth: form.date_of_birth || null,
        address_line1: form.address_line1,
        address_line2: form.address_line2,
        city: form.city,
        state: form.state,
        postal_code: form.postal_code,
        country: form.country,
        occupation: form.occupation,
        emergency_contact: form.emergency_contact,
      };
      const res = await api.patch('/customers/me/', payload);
      setForm(res.data);
      setMessage('Profile updated successfully.');
    } catch (err) {
      setError(extractApiError(err, 'Failed to update profile.'));
    }
  };

  const handleChangePassword = async (e) => {
    e.preventDefault();
    setMessage('');
    setError('');
    try {
      const res = await api.post('/auth/change-password/', pwForm);
      setMessage(res.data.detail);
      setPwForm({ current_password: '', new_password: '', confirm_password: '' });
    } catch (err) {
      setError(extractApiError(err, 'Password update failed.'));
    }
  };

  if (!form) return <PortalLayout><div className="card">Loading profile...</div></PortalLayout>;

  return (
    <PortalLayout>
      <h1 style={{ margin: '0 0 18px', color: 'var(--navy-900)' }}>My Profile</h1>
      {form.profile_completeness != null && (
        <div className="card" style={{ marginBottom: 18 }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 8 }}>
            <strong style={{ color: 'var(--navy-900)' }}>Profile Completeness</strong>
            <span className="badge badge-teal">{form.profile_completeness}% Complete</span>
          </div>
          <div
            role="progressbar"
            aria-valuenow={form.profile_completeness}
            aria-valuemin={0}
            aria-valuemax={100}
            style={{ height: 10, background: 'var(--slate-100)', borderRadius: 999, overflow: 'hidden' }}
          >
            <div style={{ width: `${form.profile_completeness}%`, height: '100%', background: 'var(--teal-600)' }} />
          </div>
          {Array.isArray(form.missing_fields) && form.missing_fields.length > 0 && (
            <p style={{ margin: '8px 0 0', fontSize: '0.82rem', color: 'var(--slate-600)' }}>
              Remaining fields: {form.missing_fields.map((f) => f.replaceAll('_', ' ')).join(', ')}
            </p>
          )}
        </div>
      )}
      {message && <div className="alert alert-success">{message}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      <div className="grid-2" style={{ alignItems: 'start' }}>
        <form onSubmit={handleSaveProfile} className="card">
          <h3 style={{ marginTop: 0 }}>Personal &amp; Contact Information</h3>
          <div className="grid-2">
            <div className="form-group">
              <label className="form-label">First Name</label>
              <input className="form-control" value={form.first_name || ''} onChange={update('first_name')} required />
            </div>
            <div className="form-group">
              <label className="form-label">Last Name</label>
              <input className="form-control" value={form.last_name || ''} onChange={update('last_name')} required />
            </div>
            <div className="form-group">
              <label className="form-label">Phone</label>
              <input className="form-control" value={form.phone || ''} onChange={update('phone')} />
            </div>
            <div className="form-group">
              <label className="form-label">Date of Birth</label>
              <input className="form-control" type="date" value={form.date_of_birth || ''} onChange={update('date_of_birth')} />
            </div>
            <div className="form-group">
              <label className="form-label">Occupation</label>
              <input className="form-control" value={form.occupation || ''} onChange={update('occupation')} />
            </div>
            <div className="form-group">
              <label className="form-label">Emergency Contact</label>
              <input className="form-control" value={form.emergency_contact || ''} onChange={update('emergency_contact')} />
            </div>
            <div className="form-group" style={{ gridColumn: '1 / -1' }}>
              <label className="form-label">Address Line 1</label>
              <input className="form-control" value={form.address_line1 || ''} onChange={update('address_line1')} />
            </div>
            <div className="form-group">
              <label className="form-label">City</label>
              <input className="form-control" value={form.city || ''} onChange={update('city')} />
            </div>
            <div className="form-group">
              <label className="form-label">State</label>
              <input className="form-control" value={form.state || ''} onChange={update('state')} />
            </div>
            <div className="form-group">
              <label className="form-label">Postal Code</label>
              <input className="form-control" value={form.postal_code || ''} onChange={update('postal_code')} />
            </div>
            <div className="form-group">
              <label className="form-label">Country</label>
              <input className="form-control" value={form.country || ''} onChange={update('country')} />
            </div>
          </div>
          <button type="submit" className="btn btn-primary">Save Profile</button>
        </form>

        <form onSubmit={handleChangePassword} className="card">
          <h3 style={{ marginTop: 0 }}>Security &amp; Password</h3>
          <div className="form-group">
            <label className="form-label">Current Password</label>
            <input
              className="form-control"
              type="password"
              required
              value={pwForm.current_password}
              onChange={(e) => setPwForm({ ...pwForm, current_password: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label">New Password</label>
            <input
              className="form-control"
              type="password"
              minLength={8}
              required
              value={pwForm.new_password}
              onChange={(e) => setPwForm({ ...pwForm, new_password: e.target.value })}
            />
          </div>
          <div className="form-group">
            <label className="form-label">Confirm New Password</label>
            <input
              className="form-control"
              type="password"
              minLength={8}
              required
              value={pwForm.confirm_password}
              onChange={(e) => setPwForm({ ...pwForm, confirm_password: e.target.value })}
            />
          </div>
          <button type="submit" className="btn btn-teal">Change Password</button>
        </form>
      </div>
    </PortalLayout>
  );
}
