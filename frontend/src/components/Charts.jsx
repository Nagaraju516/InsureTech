import React from 'react';

export function HorizontalBarChart({ title, items = [], valueKey = 'count', labelKey = 'label', color = '#0d9488' }) {
  const maxVal = Math.max(1, ...items.map((item) => Number(item[valueKey]) || 0));

  return (
    <div className="card">
      <h3 style={{ marginTop: 0, marginBottom: 14, color: 'var(--navy-900)' }}>{title}</h3>
      {items.length === 0 ? (
        <div className="empty-state">No chart data available yet.</div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {items.map((item, idx) => {
            const val = Number(item[valueKey]) || 0;
            const pct = Math.round((val / maxVal) * 100);
            return (
              <div key={idx}>
                <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.86rem', marginBottom: 4 }}>
                  <span style={{ fontWeight: 600, color: 'var(--slate-700)' }}>{item[labelKey]}</span>
                  <span style={{ fontWeight: 700, color: 'var(--navy-900)' }}>{val.toLocaleString()}</span>
                </div>
                <div style={{ height: 10, background: 'var(--slate-100)', borderRadius: 999, overflow: 'hidden' }}>
                  <div
                    style={{
                      width: `${pct}%`,
                      height: '100%',
                      background: color,
                      borderRadius: 999,
                      transition: 'width 0.3s ease',
                    }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}

export function StatusBadge({ status }) {
  const s = String(status || '').toUpperCase();
  let cls = 'badge badge-info';
  if (['ACTIVE', 'APPROVED', 'SETTLED', 'SUCCESS', 'LOW', 'DISMISSED'].includes(s)) {
    cls = 'badge badge-success';
  } else if (['PENDING_PAYMENT', 'UNDER REVIEW', 'ADDITIONAL INFORMATION REQUIRED', 'MEDIUM', 'ACKNOWLEDGED', 'SUBMITTED'].includes(s)) {
    cls = 'badge badge-warning';
  } else if (['REJECTED', 'FAILED', 'CANCELLED', 'EXPIRED', 'HIGH', 'CRITICAL', 'ESCALATED', 'OPEN'].includes(s)) {
    cls = 'badge badge-danger';
  }
  return <span className={cls}>{status}</span>;
}

export function formatCurrency(value) {
  const num = Number(value || 0);
  return `₹${num.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}
