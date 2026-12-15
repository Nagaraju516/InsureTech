import React from 'react';

const CLASS_MAP = {
  ACTIVE: 'badge-success',
  SUCCESS: 'badge-success',
  Approved: 'badge-success',
  Settled: 'badge-success',
  Low: 'badge-success',
  LOW: 'badge-success',
  DISMISSED: 'badge-success',
  PENDING_PAYMENT: 'badge-warning',
  PENDING: 'badge-warning',
  Submitted: 'badge-info',
  'Under Review': 'badge-info',
  'Additional Information Required': 'badge-warning',
  Moderate: 'badge-warning',
  MEDIUM: 'badge-warning',
  ACKNOWLEDGED: 'badge-info',
  OPEN: 'badge-warning',
  EXPIRED: 'badge-danger',
  CANCELLED: 'badge-danger',
  FAILED: 'badge-danger',
  Rejected: 'badge-danger',
  High: 'badge-danger',
  HIGH: 'badge-danger',
  'Very High': 'badge-danger',
  CRITICAL: 'badge-danger',
  ESCALATED: 'badge-danger',
  WITHDRAWN: 'badge-danger',
};

export default function StatusBadge({ value }) {
  const cls = CLASS_MAP[value] || 'badge-teal';
  const readable = String(value || '').replaceAll('_', ' ');
  return (
    <span className={`badge ${cls}`} role="status" aria-label={`Status: ${readable}`} title={readable}>
      {value}
    </span>
  );
}
