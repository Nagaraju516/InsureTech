import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import PortalLayout from '../../layouts/PortalLayout';
import StatusBadge from '../../components/StatusBadge';
import api from '../../services/api';

export default function AdminDashboardPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api
      .get('/analytics/dashboard/')
      .then((res) => setData(res.data))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <PortalLayout><div className="card">Loading admin analytics...</div></PortalLayout>;

  const k = data?.kpis || {};
  const cats = data?.category_distribution || [];
  const maxCatPolicies = Math.max(1, ...cats.map((c) => c.policy_count));
  const claimDist = data?.claim_status_distribution || [];
  const maxClaimCount = Math.max(1, ...claimDist.map((c) => c.count));

  return (
    <PortalLayout>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20, flexWrap: 'wrap', gap: 12 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Administrator Analytics Dashboard</h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            Live metrics computed directly from database records.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <Link to="/admin/claims" className="btn btn-primary btn-sm">Review Claims</Link>
          <Link to="/admin/fraud-alerts" className="btn btn-teal btn-sm">Fraud Alerts ({k.open_fraud_alerts ?? 0})</Link>
        </div>
      </div>

      <div className="grid-4" style={{ marginBottom: 22 }}>
        <div className="kpi-card">
          <div className="kpi-label">Total Customers</div>
          <div className="kpi-value">{k.total_customers ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Policies (Active / Total)</div>
          <div className="kpi-value">{k.active_policies ?? 0} / {k.total_policies ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Claims (Pending / Approved)</div>
          <div className="kpi-value">{k.pending_claims ?? 0} / {k.approved_claims ?? 0}</div>
        </div>
        <div className="kpi-card">
          <div className="kpi-label">Simulated Revenue (INR)</div>
          <div className="kpi-value">{Number(k.total_payment_volume || 0).toLocaleString()}</div>
        </div>
      </div>

      <div className="grid-4" style={{ marginBottom: 24 }}>
        <div className="card">
          <div className="kpi-label">Expired Policies</div>
          <div style={{ fontSize: '1.35rem', fontWeight: 800, marginTop: 4 }}>{k.expired_policies ?? 0}</div>
        </div>
        <div className="card">
          <div className="kpi-label">Rejected Claims</div>
          <div style={{ fontSize: '1.35rem', fontWeight: 800, marginTop: 4 }}>{k.rejected_claims ?? 0}</div>
        </div>
        <div className="card">
          <div className="kpi-label">Payments (OK / Failed)</div>
          <div style={{ fontSize: '1.35rem', fontWeight: 800, marginTop: 4 }}>{k.successful_payments ?? 0} / {k.failed_payments ?? 0}</div>
        </div>
        <div className="card">
          <div className="kpi-label">Avg Rating / Reviews</div>
          <div style={{ fontSize: '1.35rem', fontWeight: 800, marginTop: 4 }}>
            {k.average_rating !== null && k.average_rating !== undefined ? `${k.average_rating}/10` : 'N/A'} ({k.total_reviews ?? 0})
          </div>
        </div>
      </div>

      <div className="grid-2" style={{ marginBottom: 24 }}>
        <div className="card">
          <h3 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Insurance Category Distribution</h3>
          <div style={{ display: 'grid', gap: 12 }}>
            {cats.map((c) => (
              <div key={c.category_code}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.88rem', marginBottom: 4 }}>
                  <strong>{c.category_name}</strong>
                  <span>{c.policy_count} policies ({c.active_count} active)</span>
                </div>
                <div style={{ background: 'var(--slate-100)', borderRadius: 6, height: 12, overflow: 'hidden' }}>
                  <div
                    style={{
                      width: `${Math.max(4, (c.policy_count / maxCatPolicies) * 100)}%`,
                      height: '100%',
                      background: 'var(--navy-800)',
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <h3 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Claim Status Breakdown</h3>
          <div style={{ display: 'grid', gap: 12 }}>
            {claimDist.map((row) => (
              <div key={row.status}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.88rem', marginBottom: 4 }}>
                  <span>{row.status}</span>
                  <strong>{row.count}</strong>
                </div>
                <div style={{ background: 'var(--slate-100)', borderRadius: 6, height: 12, overflow: 'hidden' }}>
                  <div
                    style={{
                      width: `${row.count > 0 ? Math.max(8, (row.count / maxClaimCount) * 100) : 0}%`,
                      height: '100%',
                      background: 'var(--teal-600)',
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Recent Advisory Fraud Alerts</h3>
        {data?.recent_suspicious_alerts?.length ? (
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Claim Ref</th><th>Fraud Score</th><th>Severity</th><th>Status</th></tr>
              </thead>
              <tbody>
                {data.recent_suspicious_alerts.map((a) => (
                  <tr key={a.id}>
                    <td><strong>{a.claim_reference}</strong></td>
                    <td>{a.fraud_score} / 100</td>
                    <td><StatusBadge value={a.severity} /></td>
                    <td><StatusBadge value={a.status} /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="empty-state">No open suspicious claim alerts.</div>
        )}
      </div>
    </PortalLayout>
  );
}
