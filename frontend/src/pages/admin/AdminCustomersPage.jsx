import React, { useEffect, useState } from 'react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge } from '../../components/Charts';
import api, { extractApiError } from '../../services/api';

export default function AdminCustomersPage() {
  const [customers, setCustomers] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selected, setSelected] = useState(null);

  const loadCustomers = (q = '') => {
    setLoading(true);
    const param = q ? `?search=${encodeURIComponent(q)}` : '';
    api
      .get(`/customers/${param}`)
      .then((res) => setCustomers(res.data?.results || res.data || []))
      .catch(() => setError('Failed to fetch customers.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadCustomers();
  }, []);

  const toggleActive = async (cust) => {
    try {
      await api.patch(`/customers/${cust.id}/`, { is_active: !cust.is_active });
      loadCustomers(search);
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  return (
    <PortalLayout role="ADMIN">
      <h1 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Customer Management</h1>
      <div className="card" style={{ marginBottom: 18 }}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            loadCustomers(search);
          }}
          style={{ display: 'flex', gap: 10 }}
        >
          <input
            className="form-control"
            placeholder="Search by username, name, email, phone, or city..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
          <button type="submit" className="btn btn-primary">Search</button>
        </form>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {loading ? (
        <div className="card">Loading customers...</div>
      ) : customers.length === 0 ? (
        <div className="empty-state">No customers match your search.</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Customer</th>
                <th>Email &amp; Phone</th>
                <th>Location</th>
                <th>Policies / Claims</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {customers.map((c) => (
                <tr key={c.id}>
                  <td>
                    <strong>{c.first_name} {c.last_name}</strong>
                    <div style={{ fontSize: '0.82rem', color: 'var(--slate-600)' }}>@{c.username}</div>
                  </td>
                  <td style={{ fontSize: '0.86rem' }}>
                    <div>{c.email}</div>
                    <div>{c.phone || '—'}</div>
                  </td>
                  <td style={{ fontSize: '0.86rem' }}>{[c.city, c.state].filter(Boolean).join(', ') || '—'}</td>
                  <td>{c.policies_count} policies · {c.claims_count} claims</td>
                  <td><StatusBadge status={c.is_active ? 'ACTIVE' : 'CANCELLED'} /></td>
                  <td>
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => setSelected(c)}>
                        Details
                      </button>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => toggleActive(c)}>
                        {c.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selected && (
        <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Customer Profile Detail">
          <div className="modal-panel">
            <h2 style={{ marginTop: 0, color: 'var(--navy-900)' }}>
              {selected.first_name} {selected.last_name} (@{selected.username})
            </h2>
            <div className="card" style={{ background: 'var(--slate-50)' }}>
              <p><strong>Email:</strong> {selected.email}</p>
              <p><strong>Phone:</strong> {selected.phone || '—'}</p>
              <p><strong>Date of Birth:</strong> {selected.date_of_birth || '—'}</p>
              <p><strong>Address:</strong> {[selected.address_line1, selected.city, selected.state, selected.postal_code].filter(Boolean).join(', ') || '—'}</p>
              <p><strong>Occupation:</strong> {selected.occupation || '—'}</p>
              <p><strong>Emergency Contact:</strong> {selected.emergency_contact || '—'}</p>
              <p style={{ marginBottom: 0 }}><strong>Activity:</strong> {selected.policies_count} policies · {selected.claims_count} claims</p>
            </div>
            <div style={{ marginTop: 14, display: 'flex', justifyContent: 'flex-end' }}>
              <button type="button" className="btn btn-primary" onClick={() => setSelected(null)}>Close</button>
            </div>
          </div>
        </div>
      )}
    </PortalLayout>
  );
}
