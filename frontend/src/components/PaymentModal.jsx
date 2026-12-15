import React, { useEffect, useState } from 'react';
import { CheckCircle2, CreditCard, XCircle } from 'lucide-react';
import api, { extractApiError } from '../services/api';
import { formatCurrency } from './Charts';

export function PaymentModal({ policy, amountOverride, purpose = 'AUTO', onClose, onCompleted, onSuccess }) {
  const [paymentMethod, setPaymentMethod] = useState('SIMULATED_GATEWAY');
  const [simulateOutcome, setSimulateOutcome] = useState('SUCCESS');
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [receipt, setReceipt] = useState(null);

  useEffect(() => {
    const onKeyDown = (e) => {
      if (e.key === 'Escape' && onClose) onClose();
    };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, [onClose]);

  if (!policy) return null;

  const amount = amountOverride || policy.premium_amount;

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSubmitting(true);
    setError('');
    try {
      const res = await api.post('/payments/simulate/', {
        policy_id: policy.id,
        payment_method: paymentMethod,
        simulate_outcome: simulateOutcome,
        purpose,
      });
      setReceipt(res.data);
      if (onCompleted) onCompleted(res.data);
      if (onSuccess) onSuccess(res.data);
    } catch (err) {
      if (err?.response?.status === 402 && err?.response?.data?.transaction_reference) {
        setReceipt(err.response.data);
        if (onCompleted) onCompleted(err.response.data);
        if (onSuccess) onSuccess(err.response.data);
      } else {
        setError(extractApiError(err, 'Simulated payment error.'));
      }
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Simulated Payment Gateway">
      <div className="modal-panel">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 14 }}>
          <h2 style={{ margin: 0, color: 'var(--navy-900)', display: 'flex', alignItems: 'center', gap: 8 }}>
            <CreditCard size={22} color="var(--teal-600)" />
            Cash-Free Simulated Payment Gateway
          </h2>
          <button
            type="button"
            className="btn btn-outline btn-sm"
            aria-label="Close simulated payment dialog"
            onClick={onClose}
          >
            Close
          </button>
        </div>

        <div className="alert alert-info">
          Safe demonstration checkout: no real money, bank credentials, or card numbers are ever collected.
        </div>

        {!receipt ? (
          <form onSubmit={handleSubmit}>
            <div className="card" style={{ background: 'var(--slate-50)', marginBottom: 16 }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                <span>Policy Number</span>
                <strong>{policy.policy_number}</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 6 }}>
                <span>Plan</span>
                <strong>{policy.product_name}</strong>
              </div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '1.1rem' }}>
                <span>Total Payable</span>
                <strong style={{ color: 'var(--navy-900)' }}>{formatCurrency(amount)}</strong>
              </div>
            </div>

            {error && <div className="alert alert-error">{error}</div>}

            <div className="form-group">
              <label className="form-label" htmlFor="pay-method">
                Simulated Method
              </label>
              <select
                id="pay-method"
                className="form-control"
                value={paymentMethod}
                onChange={(e) => setPaymentMethod(e.target.value)}
              >
                <option value="SIMULATED_GATEWAY">Simulated Gateway</option>
                <option value="SIMULATED_UPI">Simulated UPI</option>
                <option value="SIMULATED_NETBANKING">Simulated NetBanking</option>
                <option value="SIMULATED_WALLET">Simulated Wallet</option>
              </select>
              <small style={{ color: 'var(--slate-600)', display: 'block', marginTop: 4 }}>
                No card numbers, CVV, or bank credentials are collected or stored.
              </small>
            </div>

            <div className="form-group">
              <label className="form-label" htmlFor="pay-outcome">
                Simulation Mode (Test Success or Failure)
              </label>
              <select
                id="pay-outcome"
                className="form-control"
                value={simulateOutcome}
                onChange={(e) => setSimulateOutcome(e.target.value)}
              >
                <option value="SUCCESS">Simulate Payment Success</option>
                <option value="FAILURE">Simulate Payment Failure</option>
              </select>
            </div>

            <div style={{ display: 'flex', gap: 10, justifyContent: 'flex-end' }}>
              <button type="button" className="btn btn-outline" onClick={onClose}>
                Cancel
              </button>
              <button type="submit" className="btn btn-teal" disabled={submitting}>
                {submitting ? 'Processing...' : `Confirm Simulated Payment (${formatCurrency(amount)})`}
              </button>
            </div>
          </form>
        ) : (
          <div>
            <div className={`alert ${receipt.status === 'SUCCESS' ? 'alert-success' : 'alert-error'}`}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                {receipt.status === 'SUCCESS' ? <CheckCircle2 size={20} /> : <XCircle size={20} />}
                <strong>
                  {receipt.status === 'SUCCESS'
                    ? 'Simulated Payment Confirmed & Policy Activated!'
                    : `Simulated Payment Failed: ${receipt.failure_reason}`}
                </strong>
              </div>
            </div>
            <div className="card" style={{ background: 'var(--slate-50)' }}>
              <p style={{ margin: '4px 0' }}>
                <strong>Transaction Ref:</strong> {receipt.transaction_reference}
              </p>
              <p style={{ margin: '4px 0' }}>
                <strong>Receipt Number:</strong> {receipt.receipt_number}
              </p>
              <p style={{ margin: '4px 0' }}>
                <strong>Amount:</strong> {formatCurrency(receipt.amount)}
              </p>
              <p style={{ margin: '4px 0' }}>
                <strong>Method:</strong> {receipt.payment_method}
              </p>
              <p style={{ margin: '4px 0' }}>
                <strong>Status:</strong> {receipt.status}
              </p>
            </div>
            <div style={{ marginTop: 16, display: 'flex', justifyContent: 'flex-end', gap: 10 }}>
              <button type="button" className="btn btn-outline" onClick={() => window.print()}>
                Print Receipt
              </button>
              <button type="button" className="btn btn-primary" onClick={onClose}>
                Done
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default PaymentModal;
