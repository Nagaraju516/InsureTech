import React, { useEffect, useState } from 'react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge, formatCurrency } from '../../components/Charts';
import api from '../../services/api';

export default function AdminPoliciesPage() {
  const [policies, setPolicies] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [sweepMsg, setSweepMsg] = useState('');

  const loadPolicies = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (statusFilter) params.set('status', statusFilter);
    if (categoryFilter) params.set('category', categoryFilter);
    api
      .get(`/policies/admin/?${params.toString()}`)
      .then((res) => setPolicies(res.data?.results || res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadPolicies();
  }, [statusFilter, categoryFilter]);

  const updateStatus = async (id, status) => {
    await api.patch(`/policies/admin/${id}/`, { status });
    loadPolicies();
  };

  const runRenewalSweep = async () => {
    const res = await api.post('/policies/admin/check-renewals/', { window_days: 30 });
    setSweepMsg(
      `Sweep completed: ${res.data.expired_marked} expired, ${res.data.renewal_reminders_sent} renewal reminder(s) sent.`
    );
    loadPolicies();
  };

  const exportCsv = async () => {
    const q = statusFilter ? `?status=${statusFilter}` : '';
    const res = await api.get(`/policies/admin/export-csv/${q}`, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', 'insuretech_policies_export.csv');
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  };

  return (
    <PortalLayout role="ADMIN">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 20 }}>
        <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Policy Management</h1>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <button type="button" className="btn btn-outline btn-sm" onClick={exportCsv}>
            Export CSV
          </button>
          <button type="button" className="btn btn-teal btn-sm" onClick={runRenewalSweep}>
            Run Expiry &amp; Renewal Sweep
          </button>
          <select className="form-control" style={{ width: 170 }} value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)}>
            <option value="">All Categories</option>
            <option value="HEALTH">Health</option>
            <option value="LIFE">Life</option>
            <option value="VEHICLE">Vehicle</option>
            <option value="PROPERTY">Property</option>
          </select>
          <select className="form-control" style={{ width: 180 }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="PENDING_PAYMENT">Pending Payment</option>
            <option value="EXPIRED">Expired</option>
            <option value="CANCELLED">Cancelled</option>
          </select>
        </div>
      </div>

      {sweepMsg && <div className="alert alert-success">{sweepMsg}</div>}

      {loading ? (
        <div className="card">Loading policies...</div>
      ) : policies.length === 0 ? (
        <div className="empty-state">No policies found.</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Policy #</th>
                <th>Customer</th>
                <th>Product</th>
                <th>Coverage</th>
                <th>Premium</th>
                <th>Window</th>
                <th>Status</th>
                <th>Admin Action</th>
              </tr>
            </thead>
            <tbody>
              {policies.map((p) => (
                <tr key={p.id}>
                  <td><strong>{p.policy_number}</strong></td>
                  <td>{p.customer_name}</td>
                  <td>
                    <div>{p.product_name}</div>
                    <span className="badge badge-teal">{p.category_code}</span>
                  </td>
                  <td>{formatCurrency(p.coverage_amount)}</td>
                  <td>{formatCurrency(p.premium_amount)}</td>
                  <td style={{ fontSize: '0.84rem' }}>{p.start_date} → {p.end_date}</td>
                  <td><StatusBadge status={p.status} /></td>
                  <td>
                    <select
                      aria-label={`Change status for ${p.policy_number}`}
                      className="form-control"
                      style={{ minWidth: 140, padding: '6px 8px', fontSize: '0.82rem' }}
                      value={p.status}
                      onChange={(e) => updateStatus(p.id, e.target.value)}
                    >
                      <option value="PENDING_PAYMENT">PENDING_PAYMENT</option>
                      <option value="ACTIVE">ACTIVE</option>
                      <option value="EXPIRED">EXPIRED</option>
                      <option value="CANCELLED">CANCELLED</option>
                    </select>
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
