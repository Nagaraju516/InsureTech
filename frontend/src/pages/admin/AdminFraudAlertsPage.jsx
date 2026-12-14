import React, { useEffect, useState } from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge, formatCurrency } from '../../components/Charts';
import api, { extractApiError } from '../../services/api';

export default function AdminFraudAlertsPage() {
  const [alerts, setAlerts] = useState([]);
  const [fraudRules, setFraudRules] = useState([]);
  const [showRules, setShowRules] = useState(false);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('');
  const [retrainMsg, setRetrainMsg] = useState('');
  const [error, setError] = useState('');
  const [editing, setEditing] = useState(null);
  const [newStatus, setNewStatus] = useState('ACKNOWLEDGED');
  const [notes, setNotes] = useState('');

  const loadAlerts = () => {
    setLoading(true);
    const q = statusFilter ? `?status=${statusFilter}` : '';
    api
      .get(`/intelligence/fraud-alerts/${q}`)
      .then((res) => setAlerts(res.data?.results || res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadAlerts();
  }, [statusFilter]);

  useEffect(() => {
    api
      .get('/intelligence/fraud-rules/')
      .then((res) => setFraudRules(res.data?.rules || []))
      .catch(() => {});
  }, []);

  const handleRetrain = async () => {
    setRetrainMsg('');
    try {
      const res = await api.post('/intelligence/models/retrain/');
      setRetrainMsg(res.data.detail || 'Local AI/ML models retrained.');
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  const handleResolve = async (e) => {
    e.preventDefault();
    try {
      await api.patch(`/intelligence/fraud-alerts/${editing.id}/`, {
        status: newStatus,
        resolution_notes: notes,
      });
      setEditing(null);
      loadAlerts();
    } catch (err) {
      setError(extractApiError(err));
    }
  };

  return (
    <PortalLayout role="ADMIN">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)', display: 'flex', alignItems: 'center', gap: 10 }}>
            <AlertTriangle size={24} color="var(--warning)" />
            Advisory Fraud Alerts
          </h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            Local ML + rule-based suspicious claim indicators. Strictly advisory for human review.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <select className="form-control" style={{ width: 180 }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All Alert Statuses</option>
            <option value="OPEN">Open</option>
            <option value="ESCALATED">Escalated</option>
            <option value="ACKNOWLEDGED">Acknowledged</option>
            <option value="DISMISSED">Dismissed</option>
          </select>
          <button type="button" className="btn btn-outline btn-sm" onClick={() => setShowRules(!showRules)}>
            {showRules ? 'Hide Rules' : 'Rule Reference'}
          </button>
          <button type="button" className="btn btn-outline btn-sm" onClick={handleRetrain}>
            <RefreshCw size={14} /> Retrain Local ML
          </button>
        </div>
      </div>

      {showRules && fraudRules.length > 0 && (
        <div className="card" style={{ marginBottom: 18 }}>
          <h3 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Transparent Advisory Fraud Rules</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Rule Code</th><th>Severity</th><th>Weight</th><th>Trigger Condition</th></tr>
              </thead>
              <tbody>
                {fraudRules.map((r) => (
                  <tr key={r.code}>
                    <td><code>{r.code}</code></td>
                    <td><StatusBadge status={r.severity} /></td>
                    <td>+{r.weight}</td>
                    <td>{r.trigger}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {retrainMsg && <div className="alert alert-success">{retrainMsg}</div>}
      {error && <div className="alert alert-error">{error}</div>}

      {loading ? (
        <div className="card">Loading fraud alerts...</div>
      ) : alerts.length === 0 ? (
        <div className="empty-state">No fraud alerts match this filter.</div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          {alerts.map((a) => (
            <div key={a.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 10 }}>
                <div>
                  <strong style={{ color: 'var(--navy-900)', fontSize: '1.05rem' }}>{a.claim_reference}</strong>{' '}
                  <StatusBadge status={a.severity} />{' '}
                  <StatusBadge status={a.status} />
                  <div style={{ fontSize: '0.86rem', color: 'var(--slate-600)', marginTop: 4 }}>
                    Customer: {a.customer_name} · Policy: {a.policy_number} · Claim: {formatCurrency(a.claim_amount)} · Fraud Score: <strong>{a.fraud_score}/100</strong>
                  </div>
                </div>
                <button
                  type="button"
                  className="btn btn-primary btn-sm"
                  onClick={() => {
                    setEditing(a);
                    setNewStatus(a.status);
                    setNotes(a.resolution_notes || '');
                  }}
                >
                  Triage Alert
                </button>
              </div>
              <p style={{ margin: '10px 0 6px', fontSize: '0.9rem', color: 'var(--slate-700)' }}>{a.explanation}</p>
              <div style={{ background: 'var(--slate-50)', padding: 10, borderRadius: 8, fontSize: '0.85rem' }}>
                <strong>Indicators:</strong>
                <ul style={{ margin: '4px 0', paddingLeft: 18 }}>
                  {(a.suspicious_indicators || []).map((ind, idx) => (
                    <li key={idx}><strong>{ind.code}:</strong> {ind.detail}</li>
                  ))}
                </ul>
                <div><strong>Recommendation:</strong> {a.review_recommendation}</div>
              </div>
            </div>
          ))}
        </div>
      )}

      {editing && (
        <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Triage Fraud Alert">
          <div className="modal-panel">
            <h2 style={{ marginTop: 0 }}>Triage Alert for {editing.claim_reference}</h2>
            <form onSubmit={handleResolve}>
              <div className="form-group">
                <label className="form-label">Alert Status</label>
                <select className="form-control" value={newStatus} onChange={(e) => setNewStatus(e.target.value)}>
                  <option value="OPEN">OPEN</option>
                  <option value="ACKNOWLEDGED">ACKNOWLEDGED</option>
                  <option value="ESCALATED">ESCALATED</option>
                  <option value="DISMISSED">DISMISSED</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Investigator Notes</label>
                <textarea className="form-control" rows={3} value={notes} onChange={(e) => setNotes(e.target.value)} />
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
                <button type="button" className="btn btn-outline" onClick={() => setEditing(null)}>Cancel</button>
                <button type="submit" className="btn btn-teal">Save Triage</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PortalLayout>
  );
}
