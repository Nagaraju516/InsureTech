import React, { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Download, RefreshCw, XCircle } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge, formatCurrency } from '../../components/Charts';
import { PaymentModal } from '../../components/PaymentModal';
import api, { extractApiError } from '../../services/api';

export default function MyPoliciesPage() {
  const [policies, setPolicies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [payTarget, setPayTarget] = useState(null);
  const [renewInfo, setRenewInfo] = useState(null);
  const [error, setError] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [query, setQuery] = useState('');

  const loadPolicies = () => {
    setLoading(true);
    const q = statusFilter ? `?status=${statusFilter}` : '';
    api
      .get(`/policies/my/${q}`)
      .then((res) => setPolicies(res.data?.results || res.data || []))
      .catch(() => setError('Failed to fetch policies.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadPolicies();
  }, [statusFilter]);

  const handleRenew = async (policy) => {
    setError('');
    try {
      const res = await api.post(`/policies/${policy.id}/renew/`, { duration_years: 1 });
      setRenewInfo({ policy: res.data.policy, amount: res.data.renewal_quote.amount });
    } catch (err) {
      setError(extractApiError(err, 'Unable to initiate renewal.'));
    }
  };

  const handleDownloadCertificate = async (policy) => {
    setError('');
    try {
      const res = await api.get(`/policies/${policy.id}/certificate/`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${policy.policy_number}_certificate.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      setError(extractApiError(err, 'Unable to download policy certificate.'));
    }
  };

  const handleCancelPolicy = async (policy) => {
    setError('');
    try {
      await api.post(`/policies/${policy.id}/cancel/`, { reason: 'Customer cancelled before payment' });
      loadPolicies();
    } catch (err) {
      setError(extractApiError(err, 'Unable to cancel policy.'));
    }
  };

  return (
    <PortalLayout role="CUSTOMER">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>My Insurance Policies</h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            View policy details, activate pending policies via simulated payment, or renew coverage.
          </p>
        </div>
        <div style={{ display: 'flex', gap: 10, flexWrap: 'wrap' }}>
          <input
            type="text"
            aria-label="Search policies"
            className="form-control"
            style={{ width: 210 }}
            placeholder="Search policy # or product..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
          />
          <select className="form-control" style={{ width: 180 }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
            <option value="">All Statuses</option>
            <option value="ACTIVE">Active</option>
            <option value="PENDING_PAYMENT">Pending Payment</option>
            <option value="EXPIRED">Expired</option>
            <option value="CANCELLED">Cancelled</option>
          </select>
          <Link to="/policies" className="btn btn-teal btn-sm">Buy New Policy</Link>
        </div>
      </div>

      {error && <div className="alert alert-error">{error}</div>}

      {loading ? (
        <div className="card">Loading policies...</div>
      ) : policies.length === 0 ? (
        <div className="empty-state">
          No policies found. <Link to="/policies" style={{ color: 'var(--teal-600)', fontWeight: 600 }}>Explore Plans</Link>
        </div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Policy #</th>
                <th>Product &amp; Category</th>
                <th>Holder / Asset</th>
                <th>Coverage</th>
                <th>Premium</th>
                <th>Period</th>
                <th>Status</th>
                <th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {policies
                .filter((p) => {
                  const q = query.trim().toLowerCase();
                  if (!q) return true;
                  return (
                    (p.policy_number || '').toLowerCase().includes(q) ||
                    (p.product_name || '').toLowerCase().includes(q) ||
                    (p.category_code || '').toLowerCase().includes(q)
                  );
                })
                .map((p) => {
                const pendingRenewal = p.metadata?.pending_renewal;
                return (
                  <tr key={p.id}>
                    <td><strong>{p.policy_number}</strong></td>
                    <td>
                      <div>{p.product_name}</div>
                      <span className="badge badge-teal">{p.category_code}</span>
                    </td>
                    <td style={{ fontSize: '0.84rem' }}>
                      <div>{p.policy_holder?.full_name}</div>
                      {p.policy_holder?.nominee_name && <div>Nominee: {p.policy_holder.nominee_name}</div>}
                      {p.policy_holder?.vehicle_registration && <div>Reg: {p.policy_holder.vehicle_registration}</div>}
                      {p.policy_holder?.property_address && <div>Prop: {p.policy_holder.property_address}</div>}
                    </td>
                    <td>{formatCurrency(p.coverage_amount)}</td>
                    <td>{formatCurrency(p.premium_amount)}</td>
                    <td style={{ fontSize: '0.84rem' }}>
                      <div>{p.start_date} → {p.end_date}</div>
                      {p.status === 'ACTIVE' && p.days_until_expiry != null && p.days_until_expiry <= 30 && p.days_until_expiry >= 0 && (
                        <span className="badge badge-warning" style={{ marginTop: 4 }}>
                          Expires in {p.days_until_expiry}d
                        </span>
                      )}
                    </td>
                    <td><StatusBadge status={p.status} /></td>
                    <td>
                      <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap' }}>
                        {p.status === 'PENDING_PAYMENT' && (
                          <button type="button" className="btn btn-teal btn-sm" onClick={() => setPayTarget({ policy: p, purpose: 'INITIAL' })}>
                            Pay &amp; Activate
                          </button>
                        )}
                        {pendingRenewal && p.status !== 'PENDING_PAYMENT' && (
                          <button
                            type="button"
                            className="btn btn-teal btn-sm"
                            onClick={() => setPayTarget({ policy: p, amountOverride: pendingRenewal.renewal_premium, purpose: 'RENEWAL' })}
                          >
                            Pay Renewal ({formatCurrency(pendingRenewal.renewal_premium)})
                          </button>
                        )}
                        {(p.status === 'ACTIVE' || p.status === 'EXPIRED') && !pendingRenewal && (
                          <button type="button" className="btn btn-outline btn-sm" onClick={() => handleRenew(p)}>
                            <RefreshCw size={13} /> Renew (+1 yr)
                          </button>
                        )}
                        {p.status === 'ACTIVE' && (
                          <Link to={`/claims/new?policyId=${p.id}`} className="btn btn-primary btn-sm">
                            Claim
                          </Link>
                        )}
                        <button type="button" className="btn btn-outline btn-sm" onClick={() => handleDownloadCertificate(p)}>
                          <Download size={13} /> PDF
                        </button>
                        {p.status === 'PENDING_PAYMENT' && (
                          <button type="button" className="btn btn-outline btn-sm" onClick={() => handleCancelPolicy(p)}>
                            <XCircle size={13} /> Cancel
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}

      {payTarget && (
        <PaymentModal
          policy={payTarget.policy}
          amountOverride={payTarget.amountOverride}
          purpose={payTarget.purpose}
          onClose={() => {
            setPayTarget(null);
            loadPolicies();
          }}
        />
      )}

      {renewInfo && (
        <PaymentModal
          policy={renewInfo.policy}
          amountOverride={renewInfo.amount}
          purpose="RENEWAL"
          onClose={() => {
            setRenewInfo(null);
            loadPolicies();
          }}
        />
      )}
    </PortalLayout>
  );
}
