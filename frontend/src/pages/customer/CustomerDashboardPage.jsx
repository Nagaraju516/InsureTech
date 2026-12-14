import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import api from '../../services/api';
import { PortalLayout } from '../../components/Layout';
import StatusBadge from '../../components/StatusBadge';
import RatingWidget from '../../components/RatingWidget';
import { formatCurrency } from '../../components/Charts';

export default function CustomerDashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get('/customers/dashboard/')
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) {
    return (
      <PortalLayout>
        <div className="card">Loading customer dashboard...</div>
      </PortalLayout>
    );
  }

  const stats = data?.stats || {};
  return (
    <PortalLayout>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 22 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>
            Welcome back, {data?.profile?.first_name || data?.profile?.username}
          </h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            Manage your active policies, illustrative quotes, simulated payments, and claims.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <Link to="/policies" className="btn btn-primary btn-sm">Browse Plans</Link>
          <Link to="/claims/new" className="btn btn-teal btn-sm">Submit Claim</Link>
        </div>
      </div>

      <div className="grid-4" style={{ marginBottom: 24 }}>
        <div className="kpi-card">
          <div className="kpi-label">Active Policies</div>
          <div className="kpi-value">{stats.active_policies ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Pending Payment</div>
          <div className="kpi-value">{stats.pending_payment_policies ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Pending Claims</div>
          <div className="kpi-value">{stats.pending_claims ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Simulated Paid (INR)</div>
          <div className="kpi-value">{Number(stats.total_paid || 0).toLocaleString()}</div>
        </div>
      </div>

      {(data?.coverage_by_category || []).length > 0 && (
        <div className="card" style={{ marginBottom: 22 }}>
          <h3 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Active Sum Insured by Category</h3>
          <div className="grid-4">
            {data.coverage_by_category.map((item) => (
              <div key={item.category} style={{ background: 'var(--slate-50)', padding: 12, borderRadius: 8 }}>
                <span className="badge badge-teal">{item.category}</span>
                <div style={{ fontWeight: 800, fontSize: '1.05rem', marginTop: 6, color: 'var(--navy-900)' }}>
                  {formatCurrency(item.total_coverage)}
                </div>
                <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>{item.count} active policy(s)</div>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="grid-2">
        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <h3 style={{ margin: 0, color: 'var(--navy-900)' }}>Recent Policies</h3>
            <Link to="/my-policies" style={{ color: 'var(--teal-600)', fontSize: '0.88rem', fontWeight: 600 }}>View All</Link>
          </div>
          {data?.recent_policies?.length ? (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Policy No</th><th>Product</th><th>Status</th></tr>
                </thead>
                <tbody>
                  {data.recent_policies.map((p) => (
                    <tr key={p.id}>
                      <td><strong>{p.policy_number}</strong></td>
                      <td>{p.product_name}</td>
                      <td><StatusBadge value={p.status} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="empty-state">No policies yet. Explore plans to get started.</div>
          )}
        </div>

        <div className="card">
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
            <h3 style={{ margin: 0, color: 'var(--navy-900)' }}>Recent Claims</h3>
            <Link to="/claims" style={{ color: 'var(--teal-600)', fontSize: '0.88rem', fontWeight: 600 }}>Track Claims</Link>
          </div>
          {data?.recent_claims?.length ? (
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Claim Ref</th><th>Title</th><th>Status</th></tr>
                </thead>
                <tbody>
                  {data.recent_claims.map((c) => (
                    <tr key={c.id}>
                      <td><strong>{c.claim_reference}</strong></td>
                      <td>{c.title}</td>
                      <td><StatusBadge value={c.status} /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          ) : (
            <div className="empty-state">No claims filed yet.</div>
          )}
        </div>
      </div>

      <RatingWidget />
    </PortalLayout>
  );
}
