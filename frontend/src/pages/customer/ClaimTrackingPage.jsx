import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Download, Upload } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge, formatCurrency } from '../../components/Charts';
import api, { extractApiError } from '../../services/api';

export default function ClaimTrackingPage() {
  const [claims, setClaims] = useState([]);
  const [loading, setLoading] = useState(true);
  const [statusFilter, setStatusFilter] = useState('');
  const [searchQuery, setSearchQuery] = useState('');
  const [error, setError] = useState('');
  const [uploadMsg, setUploadMsg] = useState('');

  const loadClaims = () => {
    setLoading(true);
    const q = statusFilter ? `?status=${encodeURIComponent(statusFilter)}` : '';
    api
      .get(`/claims/my/${q}`)
      .then((res) => setClaims(res.data?.results || res.data || []))
      .catch(() => setError('Failed to load claims.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadClaims();
  }, [statusFilter]);

  const handleDownload = async (doc) => {
    try {
      const res = await api.get(`/claims/documents/${doc.id}/download/`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', doc.file_name);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(extractApiError(err, 'Unable to download document.'));
    }
  };

  const handleUploadExtra = async (claimId, file) => {
    if (!file) return;
    setError('');
    setUploadMsg('');
    const formData = new FormData();
    formData.append('file', file);
    try {
      await api.post(`/claims/${claimId}/documents/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setUploadMsg('Supporting document uploaded successfully.');
      loadClaims();
    } catch (err) {
      setError(extractApiError(err, 'Document upload failed.'));
    }
  };

  const handleWithdraw = async (claimId) => {
    setError('');
    try {
      await api.post(`/claims/${claimId}/withdraw/`, { reason: 'Customer withdrew claim before review' });
      setUploadMsg('Claim withdrawn successfully.');
      loadClaims();
    } catch (err) {
      setError(extractApiError(err, 'Unable to withdraw claim.'));
    }
  };

  return (
    <PortalLayout role="CUSTOMER">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Claim Tracking</h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            Monitor claim decisions, administrator remarks, and supporting evidence.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <input
            type="text"
            aria-label="Search claims"
            className="form-control"
            style={{ width: 210 }}
            placeholder="Search claim ref or title..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
          />
          <select className="form-control" style={{ width: 220 }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="Submitted">Submitted</option>
            <option value="Under Review">Under Review</option>
            <option value="Additional Information Required">Additional Info Required</option>
            <option value="Approved">Approved</option>
            <option value="Rejected">Rejected</option>
            <option value="Settled">Settled</option>
          </select>
          <Link to="/submit-claim" className="btn btn-teal btn-sm">New Claim</Link>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}
      {uploadMsg && <div className="alert alert-success">{uploadMsg}</div>}

      {loading ? (
        <div className="card">Loading claims...</div>
      ) : claims.length === 0 ? (
        <div className="empty-state">No claims found.</div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {claims
            .filter((c) => {
              const q = searchQuery.trim().toLowerCase();
              if (!q) return true;
              return (
                (c.claim_reference || '').toLowerCase().includes(q) ||
                (c.title || '').toLowerCase().includes(q) ||
                (c.policy_number || '').toLowerCase().includes(q)
              );
            })
            .map((c) => (
            <div key={c.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', flexWrap: 'wrap', gap: 10 }}>
                <div>
                  <span className="badge badge-teal" style={{ marginRight: 8 }}>{c.category_code}</span>
                  <strong style={{ fontSize: '1.05rem', color: 'var(--navy-900)' }}>{c.claim_reference}</strong>
                  <h3 style={{ margin: '6px 0 4px', color: 'var(--navy-900)' }}>{c.title}</h3>
                  <div style={{ fontSize: '0.86rem', color: 'var(--slate-600)' }}>
                    Policy: {c.policy_number} · Incident Date: {c.incident_date}
                  </div>
                </div>
                <div style={{ textAlign: 'right' }}>
                  <StatusBadge status={c.status} />
                  <div style={{ marginTop: 6, fontWeight: 700, color: 'var(--navy-900)' }}>
                    Requested: {formatCurrency(c.claim_amount)}
                  </div>
                  {c.approved_amount != null && (
                    <div style={{ fontSize: '0.85rem', color: 'var(--success)', fontWeight: 600 }}>
                      Approved: {formatCurrency(c.approved_amount)}
                    </div>
                  )}
                </div>
              </div>

              <p style={{ color: 'var(--slate-700)', margin: '12px 0' }}>{c.description}</p>

              <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 12 }}>
                {['Submitted', 'Under Review', 'Additional Information Required', c.status === 'Rejected' ? 'Rejected' : 'Approved', 'Settled'].map((step, sIdx) => {
                  const order = ['Submitted', 'Under Review', 'Additional Information Required', c.status === 'Rejected' ? 'Rejected' : 'Approved', 'Settled'];
                  const currentIdx = order.indexOf(c.status);
                  const reached = currentIdx >= sIdx && !(c.status === 'Rejected' && step === 'Settled');
                  return (
                    <span
                      key={step}
                      className={`badge ${c.status === 'Rejected' && step === 'Rejected' ? 'badge-danger' : reached ? 'badge-teal' : ''}`}
                      style={!reached ? { background: 'var(--slate-100)', color: 'var(--slate-400)' } : undefined}
                    >
                      {sIdx + 1}. {step}
                    </span>
                  );
                })}
              </div>

              {(c.status_history || []).length > 0 && (
                <div style={{ background: 'var(--slate-50)', padding: 10, borderRadius: 8, marginBottom: 12, fontSize: '0.83rem' }}>
                  <strong>Audit Timeline:</strong>
                  <ul style={{ margin: '4px 0 0', paddingLeft: 18 }}>
                    {c.status_history.map((h) => (
                      <li key={h.id}>
                        <strong>{h.status}</strong> ({new Date(h.created_at).toLocaleString()} · {h.changed_by_username})
                        {h.remarks ? ` — ${h.remarks}` : ''}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {c.admin_remarks && (
                <div className="alert alert-info" style={{ marginBottom: 12 }}>
                  <strong>Administrator Remarks:</strong> {c.admin_remarks}
                </div>
              )}

              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12 }}>
                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center' }}>
                  <strong style={{ fontSize: '0.85rem' }}>Evidence:</strong>
                  {(c.documents || []).length === 0 ? (
                    <span style={{ fontSize: '0.85rem', color: 'var(--slate-600)' }}>No documents attached</span>
                  ) : (
                    c.documents.map((doc) => (
                      <button
                        key={doc.id}
                        type="button"
                        className="btn btn-outline btn-sm"
                        onClick={() => handleDownload(doc)}
                      >
                        <Download size={13} /> {doc.file_name}
                      </button>
                    ))
                  )}
                </div>

                <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                  {c.status === 'Submitted' && (
                    <button type="button" className="btn btn-outline btn-sm" onClick={() => handleWithdraw(c.id)}>
                      Withdraw Claim
                    </button>
                  )}
                  {!['Rejected', 'Settled'].includes(c.status) && (
                    <label className="btn btn-outline btn-sm" style={{ cursor: 'pointer' }}>
                      <Upload size={13} /> Add Document
                      <input
                        type="file"
                        hidden
                        accept=".pdf,.png,.jpg,.jpeg"
                        onChange={(e) => handleUploadExtra(c.id, e.target.files?.[0])}
                      />
                    </label>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </PortalLayout>
  );
}
