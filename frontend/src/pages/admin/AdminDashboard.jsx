import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { PortalLayout } from '../../components/Layout';
import { HorizontalBarChart, StatusBadge, formatCurrency } from '../../components/Charts';
import api from '../../services/api';

export default function AdminDashboard() {
  const [data, setData] = useState(null);
  const [trends, setTrends] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([api.get('/analytics/dashboard/'), api.get('/analytics/trends/')])
      .then(([dashRes, trendRes]) => {
        setData(dashRes.data);
        setTrends(trendRes.data);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const kpis = data?.kpis || {};

  return (
    <PortalLayout role="ADMIN">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 22 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Administrator Analytics Dashboard</h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            Real-time database KPIs, category distribution, claim pipeline, and advisory AI fraud alerts.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <Link to="/admin/claims" className="btn btn-primary btn-sm">Review Claims</Link>
          <Link to="/admin/fraud-alerts" className="btn btn-teal btn-sm">Inspect Fraud Alerts</Link>
        </div>
      </div>

      {loading ? (
        <div className="card">Loading administrator analytics...</div>
      ) : (
        <>
          <div className="grid-4" style={{ marginBottom: 20 }}>
            <div className="kpi-card">
              <div className="kpi-label">Total Customers</div>
              <div className="kpi-value">{kpis.total_customers || 0}</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>
                {kpis.active_products || 0}/{kpis.total_products || 0} active products
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Policies (Active / Total)</div>
              <div className="kpi-value">{kpis.active_policies || 0} / {kpis.total_policies || 0}</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>
                {kpis.expired_policies || 0} expired · {kpis.pending_payment_policies || 0} pending
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Claims Pipeline</div>
              <div className="kpi-value">{kpis.total_claims || 0}</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>
                {kpis.pending_claims || 0} pending · {kpis.approved_claims || 0} approved · {kpis.rejected_claims || 0} rejected
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Simulated Payment Volume</div>
              <div className="kpi-value" style={{ fontSize: '1.35rem' }}>
                {formatCurrency(kpis.total_payment_volume)}
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>
                {kpis.successful_payments || 0} success · {kpis.failed_payments || 0} failed
              </div>
            </div>
          </div>

          <div className="grid-3" style={{ marginBottom: 20 }}>
            <div className="kpi-card">
              <div className="kpi-label">Open Fraud Alerts</div>
              <div className="kpi-value" style={{ color: kpis.open_fraud_alerts > 0 ? 'var(--danger)' : 'var(--navy-900)' }}>
                {kpis.open_fraud_alerts || 0}
              </div>
              <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>
                {kpis.high_critical_fraud_alerts || 0} High / Critical severity
              </div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Avg AI Risk Score</div>
              <div className="kpi-value">{kpis.average_risk_score != null ? `${kpis.average_risk_score}/100` : 'N/A'}</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>Local underwriting model</div>
            </div>
            <div className="kpi-card">
              <div className="kpi-label">Verified User Rating</div>
              <div className="kpi-value">{kpis.average_rating != null ? `${kpis.average_rating}/10` : 'No ratings'}</div>
              <div style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>
                {kpis.total_reviews || 0} review(s) submitted
              </div>
            </div>
          </div>

          <div className="grid-2" style={{ marginBottom: 20 }}>
            <HorizontalBarChart
              title="Policies by Insurance Category"
              items={data?.category_distribution || []}
              labelKey="category_name"
              valueKey="policy_count"
              color="#0b1f3a"
            />
            <HorizontalBarChart
              title="Claims by Workflow Status"
              items={data?.claim_status_distribution || []}
              labelKey="status"
              valueKey="count"
              color="#0d9488"
            />
          </div>

          {trends && (
            <div className="grid-2" style={{ marginBottom: 20 }}>
              <HorizontalBarChart
                title="Fraud Alerts by Severity"
                items={trends.fraud_severity_breakdown || []}
                labelKey="severity"
                valueKey="count"
                color="#d97706"
              />
              <div className="card">
                <h3 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Local AI/ML Holdout Evaluation</h3>
                <p style={{ fontSize: '0.84rem', color: 'var(--slate-600)', marginTop: 0 }}>
                  Engine: <strong>{trends.local_model_metrics?.backend}</strong>
                </p>
                <div className="grid-2">
                  <div style={{ background: 'var(--slate-50)', padding: 12, borderRadius: 8 }}>
                    <div style={{ fontSize: '0.78rem', color: 'var(--slate-600)' }}>Risk Model (MAE / R²)</div>
                    <strong>
                      {trends.local_model_metrics?.risk_assessment_metrics?.mae} /{' '}
                      {trends.local_model_metrics?.risk_assessment_metrics?.r2_score}
                    </strong>
                  </div>
                  <div style={{ background: 'var(--slate-50)', padding: 12, borderRadius: 8 }}>
                    <div style={{ fontSize: '0.78rem', color: 'var(--slate-600)' }}>Fraud Model (Acc / F1)</div>
                    <strong>
                      {(Number(trends.local_model_metrics?.fraud_detection_metrics?.accuracy || 0) * 100).toFixed(1)}% /{' '}
                      {trends.local_model_metrics?.fraud_detection_metrics?.f1_score}
                    </strong>
                  </div>
                </div>
              </div>
            </div>
          )}

          <div className="card">
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <h3 style={{ margin: 0, color: 'var(--navy-900)' }}>Recent Suspicious Claim Alerts (Advisory Only)</h3>
              <Link to="/admin/fraud-alerts" style={{ color: 'var(--teal-600)', fontWeight: 600, fontSize: '0.86rem' }}>
                Manage All Alerts →
              </Link>
            </div>
            {(data?.recent_suspicious_alerts || []).length === 0 ? (
              <div className="empty-state">No open suspicious claim alerts.</div>
            ) : (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Claim Reference</th>
                      <th>Fraud Score</th>
                      <th>Severity</th>
                      <th>Status</th>
                      <th>Flagged At</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.recent_suspicious_alerts.map((a) => (
                      <tr key={a.id}>
                        <td><strong>{a.claim_reference}</strong></td>
                        <td>{a.fraud_score} / 100</td>
                        <td><StatusBadge status={a.severity} /></td>
                        <td><StatusBadge status={a.status} /></td>
                        <td style={{ fontSize: '0.84rem' }}>{new Date(a.created_at).toLocaleString()}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </>
      )}
    </PortalLayout>
  );
}
