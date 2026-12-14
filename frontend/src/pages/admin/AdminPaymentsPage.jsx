import React, { useEffect, useState } from 'react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge, formatCurrency } from '../../components/Charts';
import api from '../../services/api';

export default function AdminPaymentsPage() {
  const [payments, setPayments] = useState([]);
  const [summary, setSummary] = useState(null);
  const [statusFilter, setStatusFilter] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const q = statusFilter ? `?status=${statusFilter}` : '';
    Promise.all([api.get(`/payments/admin/${q}`), api.get('/payments/admin/summary/')])
      .then(([listRes, sumRes]) => {
        setPayments(listRes.data?.results || listRes.data || []);
        setSummary(sumRes.data);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [statusFilter]);

  return (
    <PortalLayout role="ADMIN">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 20 }}>
        <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Simulated Payment Records</h1>
        <select className="form-control" style={{ width: 180 }} value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
          <option value="">All Statuses</option>
          <option value="SUCCESS">Success</option>
          <option value="FAILED">Failed</option>
        </select>
      </div>

      {summary && (
        <div className="grid-4" style={{ marginBottom: 20 }}>
          <div className="kpi-card">
            <div className="kpi-label">Transactions</div>
            <div className="kpi-value">{summary.total_transactions}</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Success Rate</div>
            <div className="kpi-value">{summary.success_rate_percent}%</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Simulated Volume</div>
            <div className="kpi-value" style={{ fontSize: '1.3rem' }}>{formatCurrency(summary.total_successful_volume)}</div>
          </div>
          <div className="kpi-card">
            <div className="kpi-label">Failed Attempts</div>
            <div className="kpi-value">{summary.failed_transactions}</div>
          </div>
        </div>
      )}

      {loading ? (
        <div className="card">Loading payment records...</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Transaction Ref</th>
                <th>Receipt #</th>
                <th>Customer</th>
                <th>Policy #</th>
                <th>Amount</th>
                <th>Method</th>
                <th>Status</th>
                <th>Timestamp</th>
              </tr>
            </thead>
            <tbody>
              {payments.map((p) => (
                <tr key={p.id}>
                  <td><strong>{p.transaction_reference}</strong></td>
                  <td>{p.receipt_number}</td>
                  <td>{p.customer_name}</td>
                  <td>{p.policy_number}</td>
                  <td>{formatCurrency(p.amount)}</td>
                  <td>{p.payment_method}</td>
                  <td><StatusBadge status={p.status} /></td>
                  <td style={{ fontSize: '0.84rem' }}>{new Date(p.created_at).toLocaleString()}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </PortalLayout>
  );
}
