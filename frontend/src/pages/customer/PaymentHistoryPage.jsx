import React, { useEffect, useState } from 'react';
import { Download, Receipt } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge, formatCurrency } from '../../components/Charts';
import api from '../../services/api';

export default function PaymentHistoryPage() {
  const [payments, setPayments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedReceipt, setSelectedReceipt] = useState(null);
  const [statusFilter, setStatusFilter] = useState('');

  useEffect(() => {
    api
      .get('/payments/my/')
      .then((res) => setPayments(res.data?.results || res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const openReceipt = async (id) => {
    try {
      const res = await api.get(`/payments/${id}/receipt/`);
      setSelectedReceipt(res.data);
    } catch {
      // ignore
    }
  };

  const downloadReceiptPdf = async (pay) => {
    try {
      const res = await api.get(`/payments/${pay.id}/receipt-pdf/`, { responseType: 'blob' });
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `${pay.receipt_number}.pdf`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch {
      // ignore
    }
  };

  const filteredPayments = statusFilter
    ? payments.filter((p) => p.status === statusFilter)
    : payments;

  return (
    <PortalLayout role="CUSTOMER">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 16 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Payment History</h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            Cash-free simulated payment ledger and printable demonstration receipts.
          </p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <span className="badge badge-teal">{filteredPayments.length} transaction(s)</span>
          <select
            aria-label="Filter payments by status"
            className="form-control"
            style={{ width: 170 }}
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
          >
            <option value="">All Outcomes</option>
            <option value="SUCCESS">Success Only</option>
            <option value="FAILED">Failed Only</option>
          </select>
        </div>
      </div>

      {loading ? (
        <div className="card">Loading payments...</div>
      ) : filteredPayments.length === 0 ? (
        <div className="empty-state">No payment transactions recorded yet.</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Transaction Ref</th>
                <th>Receipt #</th>
                <th>Policy #</th>
                <th>Method</th>
                <th>Amount</th>
                <th>Status</th>
                <th>Date</th>
                <th>Receipt</th>
              </tr>
            </thead>
            <tbody>
              {filteredPayments.map((pay) => (
                <tr key={pay.id}>
                  <td><strong>{pay.transaction_reference}</strong></td>
                  <td>{pay.receipt_number}</td>
                  <td>{pay.policy_number}</td>
                  <td>{pay.payment_method}</td>
                  <td>{formatCurrency(pay.amount)}</td>
                  <td><StatusBadge status={pay.status} /></td>
                  <td style={{ fontSize: '0.84rem' }}>{new Date(pay.created_at).toLocaleString()}</td>
                  <td>
                    <div style={{ display: 'flex', gap: 6 }}>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => openReceipt(pay.id)}>
                        <Receipt size={14} /> View
                      </button>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => downloadReceiptPdf(pay)}>
                        <Download size={14} /> PDF
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {selectedReceipt && (
        <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Payment Receipt">
          <div className="modal-panel">
            <h2 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Simulated Payment Receipt</h2>
            <div className="card" style={{ background: 'var(--slate-50)' }}>
              <p><strong>Receipt Number:</strong> {selectedReceipt.receipt_number}</p>
              <p><strong>Transaction Ref:</strong> {selectedReceipt.transaction_reference}</p>
              <p><strong>Customer:</strong> {selectedReceipt.customer_name}</p>
              <p><strong>Policy:</strong> {selectedReceipt.policy_number} ({selectedReceipt.product_name})</p>
              <p><strong>Amount:</strong> {formatCurrency(selectedReceipt.amount)}</p>
              <p><strong>Status:</strong> {selectedReceipt.status}</p>
              {selectedReceipt.failure_reason && <p><strong>Failure Reason:</strong> {selectedReceipt.failure_reason}</p>}
              <p style={{ fontSize: '0.82rem', color: 'var(--slate-600)', marginBottom: 0 }}>
                {selectedReceipt.receipt_disclaimer}
              </p>
            </div>
            <div style={{ marginTop: 16, display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
              <button type="button" className="btn btn-teal" onClick={() => downloadReceiptPdf(selectedReceipt)}>
                <Download size={14} /> Download PDF
              </button>
              <button type="button" className="btn btn-outline" onClick={() => window.print()}>Print</button>
              <button type="button" className="btn btn-primary" onClick={() => setSelectedReceipt(null)}>Close</button>
            </div>
          </div>
        </div>
      )}
    </PortalLayout>
  );
}
