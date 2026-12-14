import React, { useEffect, useState } from 'react';
import PortalLayout from '../../layouts/PortalLayout';
import StatusBadge from '../../components/StatusBadge';
import api from '../../services/api';

export default function AdminRiskPage() {
  const [assessments, setAssessments] = useState([]);
  const [banner, setBanner] = useState('');

  const load = async () => {
    const res = await api.get('/intelligence/risk-assessments/');
    setAssessments(res.data.results || res.data);
  };

  useEffect(() => {
    load();
  }, []);

  const retrainModels = async () => {
    const res = await api.post('/intelligence/retrain/');
    setBanner(`Local AI/ML models retrained (${res.data.models?.backend || 'local'}).`);
  };

  return (
    <PortalLayout>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 16 }}>
        <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>AI Underwriting Risk Assessments</h1>
        <button type="button" className="btn btn-teal btn-sm" onClick={retrainModels}>Retrain Local ML Models</button>
      </div>
      {banner && <div className="alert alert-success">{banner}</div>}

      {assessments.length === 0 ? (
        <div className="empty-state">No risk assessments recorded yet.</div>
      ) : (
        <div style={{ display: 'grid', gap: 14 }}>
          {assessments.map((r) => (
            <div key={r.id} className="card">
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <div>
                  <strong>{r.customer_name}</strong> • {r.category_code} {r.policy_number ? `(${r.policy_number})` : ''}
                </div>
                <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                  <strong>{r.risk_score} / 100</strong>
                  <StatusBadge value={r.risk_category} />
                </div>
              </div>
              <p style={{ margin: '8px 0', fontSize: '0.9rem', color: 'var(--slate-700)' }}>{r.explanation}</p>
              <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
                {(r.contributing_factors || []).map((f, idx) => (
                  <span key={idx} className="badge badge-info">{f.factor}: {f.impact}</span>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </PortalLayout>
  );
}
