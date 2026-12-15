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
                <div
                  role="img"
                  aria-label={`${item[labelKey]}: ${val.toLocaleString()}`}
                  style={{ height: 10, background: 'var(--slate-100)', borderRadius: 999, overflow: 'hidden' }}
                >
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
  const safe = Number.isFinite(num) ? num : 0;
  return `₹${safe.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
}

const DONUT_PALETTE = ['#0b1f3a', '#0d9488', '#0284c7', '#d97706', '#059669', '#dc2626'];

export function DonutChart({ title, items = [], labelKey = 'label', valueKey = 'count' }) {
  const total = items.reduce((acc, item) => acc + (Number(item[valueKey]) || 0), 0);
  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  let cumulative = 0;

  return (
    <div className="card">
      <h3 style={{ marginTop: 0, marginBottom: 14, color: 'var(--navy-900)' }}>{title}</h3>
      {total === 0 ? (
        <div className="empty-state">No data to visualize yet.</div>
      ) : (
        <div style={{ display: 'flex', alignItems: 'center', gap: 22, flexWrap: 'wrap' }}>
          <svg width="140" height="140" viewBox="0 0 140 140" role="img" aria-label={`${title}: ${total} total`}>
            {items.map((item, idx) => {
              const val = Number(item[valueKey]) || 0;
              if (val <= 0) return null;
              const sliceLen = (val / total) * circumference;
              const dashOffset = -cumulative;
              cumulative += sliceLen;
              return (
                <circle
                  key={idx}
                  cx="70"
                  cy="70"
                  r={radius}
                  fill="transparent"
                  stroke={DONUT_PALETTE[idx % DONUT_PALETTE.length]}
                  strokeWidth="20"
                  strokeDasharray={`${sliceLen} ${circumference - sliceLen}`}
                  strokeDashoffset={dashOffset}
                  transform="rotate(-90 70 70)"
                />
              );
            })}
            <text x="70" y="74" textAnchor="middle" fontSize="16" fontWeight="800" fill="#0b1f3a">
              {total}
            </text>
          </svg>
          <div style={{ display: 'grid', gap: 6, flex: 1 }}>
            {items.map((item, idx) => (
              <div key={idx} style={{ display: 'flex', justifyContent: 'space-between', fontSize: '0.86rem' }}>
                <span style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  <span
                    style={{
                      width: 10,
                      height: 10,
                      borderRadius: 3,
                      background: DONUT_PALETTE[idx % DONUT_PALETTE.length],
                      display: 'inline-block',
                    }}
                  />
                  {item[labelKey]}
                </span>
                <strong>{item[valueKey]}</strong>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
