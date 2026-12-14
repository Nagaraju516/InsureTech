import React, { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { UploadCloud } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import { formatCurrency } from '../../components/Charts';
import api, { extractApiError } from '../../services/api';

export default function SubmitClaimPage() {
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  const [policies, setPolicies] = useState([]);
  const [policyId, setPolicyId] = useState(searchParams.get('policy') || '');
  const [claimAmount, setClaimAmount] = useState('');
  const [incidentDate, setIncidentDate] = useState(new Date().toISOString().slice(0, 10));
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [files, setFiles] = useState([]);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    api
      .get('/policies/my/?status=ACTIVE')
      .then((res) => {
        const list = res.data?.results || res.data || [];
        setPolicies(list);
        if (!policyId && list.length > 0) setPolicyId(String(list[0].id));
      })
      .catch(() => {});
  }, []);

  const selectedPolicy = policies.find((p) => String(p.id) === String(policyId));

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    try {
      const formData = new FormData();
      formData.append('policy_id', policyId);
      formData.append('claim_amount', claimAmount);
      formData.append('incident_date', incidentDate);
      formData.append('title', title);
      formData.append('description', description);
      Array.from(files).forEach((f) => formData.append('documents', f));

      await api.post('/claims/submit/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      navigate('/claims');
    } catch (err) {
      setError(extractApiError(err, 'Failed to submit claim.'));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <PortalLayout role="CUSTOMER">
      <h1 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Submit Insurance Claim</h1>
      <p style={{ color: 'var(--slate-600)' }}>
        File a claim against an active policy and attach supporting evidence (PDF, PNG, JPG up to 5 MB).
      </p>

      {policies.length === 0 ? (
        <div className="empty-state">
          You need an <strong>ACTIVE</strong> policy before submitting a claim.
        </div>
      ) : (
        <div className="card" style={{ maxWidth: 740 }}>
          {error && <div className="alert alert-error">{error}</div>}
          <form onSubmit={handleSubmit}>
            <div className="form-group">
              <label className="form-label" htmlFor="clm-pol">Active Policy *</label>
              <select id="clm-pol" className="form-control" required value={policyId} onChange={(e) => setPolicyId(e.target.value)}>
                {policies.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.policy_number} — {p.product_name} ({p.category_code}, Cover: {formatCurrency(p.coverage_amount)})
                  </option>
                ))}
              </select>
            </div>

            {selectedPolicy && (
              <div className="alert alert-info" style={{ fontSize: '0.85rem' }}>
                <strong>Selected Plan:</strong> {selectedPolicy.product_name} · Coverage Limit:{' '}
                {formatCurrency(selectedPolicy.coverage_amount)} · Window: {selectedPolicy.start_date} to {selectedPolicy.end_date}
              </div>
            )}

            <div className="grid-2">
              <div className="form-group">
                <label className="form-label" htmlFor="clm-amt">Claim Amount (₹) *</label>
                <input id="clm-amt" type="number" min="1" className="form-control" required value={claimAmount} onChange={(e) => setClaimAmount(e.target.value)} />
              </div>
              <div className="form-group">
                <label className="form-label" htmlFor="clm-date">Incident Date *</label>
                <input id="clm-date" type="date" className="form-control" required value={incidentDate} onChange={(e) => setIncidentDate(e.target.value)} />
              </div>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="clm-title">Claim Title / Summary *</label>
              <input id="clm-title" className="form-control" required placeholder="e.g. Hospitalization for Orthopedic Surgery" value={title} onChange={(e) => setTitle(e.target.value)} />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="clm-desc">Detailed Incident Description *</label>
              <textarea id="clm-desc" className="form-control" rows={4} minLength={10} required value={description} onChange={(e) => setDescription(e.target.value)} />
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="clm-docs">
                <UploadCloud size={15} style={{ verticalAlign: 'middle', marginRight: 6 }} />
                Supporting Documents (.pdf, .png, .jpg, .jpeg — max 5 MB each)
              </label>
              <input
                id="clm-docs"
                type="file"
                multiple
                accept=".pdf,.png,.jpg,.jpeg"
                className="form-control"
                onChange={(e) => setFiles(e.target.files)}
              />
            </div>

            <button type="submit" className="btn btn-teal" disabled={submitting}>
              {submitting ? 'Submitting Claim...' : 'Submit Claim'}
            </button>
          </form>
        </div>
      )}
    </PortalLayout>
  );
}
