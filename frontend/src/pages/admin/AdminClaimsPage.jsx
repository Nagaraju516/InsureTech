import React, { useEffect, useState } from 'react';
import { Download } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge, formatCurrency } from '../../components/Charts';
import api, { extractApiError } from '../../services/api';

export default function AdminClaimsPage() {
  const [claims, setClaims] = useState([]);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [reviewing, setReviewing] = useState(null);
  const [decisionStatus, setDecisionStatus] = useState('Approved');
  const [approvedAmount, setApprovedAmount] = useState('');
  const [remarks, setRemarks] = useState('');
  const [error, setError] = useState('');

  const loadClaims = () => {
    setLoading(true);
    const q = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : '';
    api
      .get(`/claims/admin/${q}`)
      .then((res) => setClaims(res.data?.results || res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadClaims();
  }, [statusFilter]);

  const openReview = (claim) => {
    setReviewing(claim);
    setDecisionStatus('Approved');
    setApprovedAmount(claim.claim_amount);
    setRemarks(claim.admin_remarks || '');
    setError('');
  };

  const submitReview = async (e) => {
    e.preventDefault();
    setError('');
    try {
      await api.post(`/claims/admin/${reviewing.id}/review/`, {
        status: decisionStatus,
        admin_remarks: remarks,
        approved_amount: ['Approved', 'Settled'].includes(decisionStatus) ? approvedAmount : null,
      });
      setReviewing(null);
      loadClaims();
    } catch (err) {
      setError(extractApiError(err, 'Unable to save review decision.'));
    }
  };

  const downloadDoc = async (doc) => {
    const res = await api.get(`/claims/documents/${doc.id}/download/`, { responseType: 'blob' });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', doc.file_name);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  };

  const handleExportClaimsCsv = async () => {
    setError('');
    try {
      const res = await api.get('/analytics/reports/?report_type=claims&export=csv', { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'text/csv' }));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', 'insuretech_claims_report.csv');
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(extractApiError(err, 'Unable to export claims CSV.'));
    }
  };

  return (
    <PortalLayout role="ADMIN">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Claim Review Workspace</h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            Human administrators make all final claim decisions. AI fraud scores are strictly advisory.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <select className="form-control" style={{ width: 230 }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="Submitted">Submitted</option>
            <option value="Under Review">Under Review</option>
            <option value="Additional Information Required">Additional Info Required</option>
            <option value="Approved">Approved</option>
            <option value="Rejected">Rejected</option>
            <option value="Settled">Settled</option>
          </select>
          <button type="button" className="btn btn-outline btn-sm" onClick={handleExportClaimsCsv}>
            <Download size={15} /> Export Claims CSV
          </button>
        </div>
      </div>

      {loading ? (
        <div className="card">Loading claims queue...</div>
      ) : claims.length === 0 ? (
        <div className="empty-state">No claims in queue.</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Claim Ref</th>
                <th>Customer &amp; Policy</th>
                <th>Amount</th>
                <th>Advisory Fraud Alert</th>
                <th>Documents</th>
                <th>Status</th>
                <th>Review</th>
              </tr>
            </thead>
            <tbody>
              {claims.map((c) => (
                <tr key={c.id}>
                  <td>
                    <strong>{c.claim_reference}</strong>
                    <div style={{ fontSize: '0.82rem', color: 'var(--slate-600)' }}>{c.title}</div>
                  </td>
                  <td style={{ fontSize: '0.86rem' }}>
                    <div>{c.customer_name}</div>
                    <div>{c.policy_number} ({c.category_code})</div>
                  </td>
                  <td>{formatCurrency(c.claim_amount)}</td>
                  <td>
                    {c.latest_fraud_alert ? (
                      <div>
                        <StatusBadge status={c.latest_fraud_alert.severity} />
                        <div style={{ fontSize: '0.78rem', marginTop: 4 }}>
                          Score: {c.latest_fraud_alert.fraud_score}/100
                        </div>
                      </div>
                    ) : (
                      '—'
                    )}
                  </td>
                  <td>
                    {(c.documents || []).length === 0 ? (
                      <span style={{ fontSize: '0.82rem', color: 'var(--slate-600)' }}>None</span>
                    ) : (
                      c.documents.map((d) => (
                        <button key={d.id} type="button" className="btn btn-outline btn-sm" onClick={() => downloadDoc(d)} style={{ marginRight: 4 }}>
                          <Download size={12} /> {d.file_name}
                        </button>
                      ))
                    )}
                  </td>
                  <td><StatusBadge status={c.status} /></td>
                  <td>
                    <button type="button" className="btn btn-primary btn-sm" onClick={() => openReview(c)}>
                      Review Claim
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {reviewing && (
        <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Review Claim">
          <div className="modal-panel">
            <h2 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Review Claim {reviewing.claim_reference}</h2>
            <p style={{ color: 'var(--slate-700)' }}>{reviewing.description}</p>

            {reviewing.latest_fraud_alert && (
              <div className="alert alert-info">
                <strong>Advisory AI Fraud Signal ({reviewing.latest_fraud_alert.severity} — {reviewing.latest_fraud_alert.fraud_score}/100):</strong>
                <div>{reviewing.latest_fraud_alert.review_recommendation}</div>
              </div>
            )}

            {error && <div className="alert alert-error">{error}</div>}

            <form onSubmit={submitReview}>
              <div className="grid-2">
                <div className="form-group">
                  <label className="form-label" htmlFor="rev-status">Decision Status</label>
                  <select id="rev-status" className="form-control" value={decisionStatus} onChange={(e) => setDecisionStatus(e.target.value)}>
                    <option value="Under Review">Under Review</option>
                    <option value="Additional Information Required">Additional Information Required</option>
                    <option value="Approved">Approved</option>
                    <option value="Rejected">Rejected</option>
                    <option value="Settled">Settled</option>
                  </select>
                </div>
                {['Approved', 'Settled'].includes(decisionStatus) && (
                  <div className="form-group">
                    <label className="form-label" htmlFor="rev-amt">Approved Payout (₹)</label>
                    <input id="rev-amt" type="number" className="form-control" required value={approvedAmount} onChange={(e) => setApprovedAmount(e.target.value)} />
                  </div>
                )}
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="rev-rem">Administrator Remarks / Reason *</label>
                <textarea id="rev-rem" className="form-control" rows={3} required value={remarks} onChange={(e) => setRemarks(e.target.value)} />
              </div>
              <div style={{ display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
                <button type="button" className="btn btn-outline" onClick={() => setReviewing(null)}>Cancel</button>
                <button type="submit" className="btn btn-teal">Save Decision</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PortalLayout>
  );
}
