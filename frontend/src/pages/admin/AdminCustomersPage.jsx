import React, { useEffect, useState } from 'react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge } from '../../components/Charts';
import api, { extractApiError } from '../../services/api';

export default function AdminCustomersPage() {
  const [customers, setCustomers] = useState([]);
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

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
                    <button type="button" className="btn btn-outline btn-sm" onClick={() => toggleActive(c)}>
                      {c.is_active ? 'Deactivate' : 'Activate'}
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </PortalLayout>
  );
}
