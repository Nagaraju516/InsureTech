import React, { useEffect, useState } from 'react';
import { Activity } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import { StatusBadge } from '../../components/Charts';
import api, { extractApiError } from '../../services/api';

export default function AdminRiskAssessmentPage() {
  const [assessments, setAssessments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [result, setResult] = useState(null);
  const [whatIf, setWhatIf] = useState(null);
  const [error, setError] = useState('');
  const [form, setForm] = useState({
    category_code: 'HEALTH',
    age: 42,
    coverage_amount: 1000000,
    duration_years: 10,
    smoker: false,
    pre_existing_conditions: false,
    vehicle_age_years: 2,
    natural_disaster_zone: false,
  });

  const loadList = () => {
    setLoading(true);
    api
      .get('/intelligence/risk-assessments/')
      .then((res) => setAssessments(res.data?.results || res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadList();
  }, []);

  const handleEvaluate = async (e) => {
    e.preventDefault();
    setError('');
    try {
      const payload = {
        ...form,
        age: Number(form.age),
        coverage_amount: Number(form.coverage_amount),
        duration_years: Number(form.duration_years),
        vehicle_age_years: Number(form.vehicle_age_years),
      };
      const [res, wifRes] = await Promise.all([
        api.post('/intelligence/risk-assessments/evaluate/', payload),
        api.post('/intelligence/risk/what-if/', payload),
      ]);
      setResult(res.data);
      setWhatIf(wifRes.data);
      loadList();
    } catch (err) {
      setError(extractApiError(err, 'Risk evaluation failed.'));
    }
  };

  return (
    <PortalLayout role="ADMIN">
      <h1 style={{ marginTop: 0, color: 'var(--navy-900)', display: 'flex', alignItems: 'center', gap: 10 }}>
        <Activity size={24} color="var(--teal-600)" />
        Local AI/ML Risk Assessment Engine (Advisory)
      </h1>

      <div className="grid-2" style={{ marginBottom: 22, alignItems: 'start' }}>
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Run Underwriting Risk Simulation</h3>
          {error && <div className="alert alert-error">{error}</div>}
          <form onSubmit={handleEvaluate}>
            <div className="grid-2">
              <div className="form-group">
                <label className="form-label">Category</label>
                <select className="form-control" value={form.category_code} onChange={(e) => setForm({ ...form, category_code: e.target.value })}>
                  <option value="HEALTH">Health</option>
                  <option value="LIFE">Life</option>
                  <option value="VEHICLE">Vehicle</option>
                  <option value="PROPERTY">Property</option>
                </select>
              </div>
              <div className="form-group">
                <label className="form-label">Applicant Age</label>
                <input type="number" min="18" max="95" className="form-control" value={form.age} onChange={(e) => setForm({ ...form, age: e.target.value })} />
              </div>
            </div>
            <div className="grid-2">
              <div className="form-group">
                <label className="form-label">Coverage Amount (₹)</label>
                <input type="number" min="1000" className="form-control" value={form.coverage_amount} onChange={(e) => setForm({ ...form, coverage_amount: e.target.value })} />
              </div>
              <div className="form-group">
                <label className="form-label">Duration (Years)</label>
                <input type="number" min="1" max="40" className="form-control" value={form.duration_years} onChange={(e) => setForm({ ...form, duration_years: e.target.value })} />
              </div>
            </div>
            <div style={{ display: 'flex', gap: 14, flexWrap: 'wrap', marginBottom: 14 }}>
              <label><input type="checkbox" checked={form.smoker} onChange={(e) => setForm({ ...form, smoker: e.target.checked })} /> Smoker</label>
              <label><input type="checkbox" checked={form.pre_existing_conditions} onChange={(e) => setForm({ ...form, pre_existing_conditions: e.target.checked })} /> Pre-existing condition</label>
              <label><input type="checkbox" checked={form.natural_disaster_zone} onChange={(e) => setForm({ ...form, natural_disaster_zone: e.target.checked })} /> Disaster zone</label>
            </div>
            <button type="submit" className="btn btn-teal">Run Local Risk Model</button>
          </form>
        </div>

        <div className="card">
          <h3 style={{ marginTop: 0 }}>Latest Assessment Result</h3>
          {!result ? (
            <div className="empty-state">Run the local model to inspect risk score, category, and contributing factors.</div>
          ) : (
            <div>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
                <div style={{ fontSize: '2rem', fontWeight: 800, color: 'var(--navy-900)' }}>
                  {result.risk_score} / 100
                </div>
                <StatusBadge status={result.risk_category} />
              </div>
              <p style={{ color: 'var(--slate-700)' }}>{result.explanation}</p>
              <strong>Contributing Factors:</strong>
              <ul style={{ paddingLeft: 18, marginTop: 6 }}>
                {(result.contributing_factors || []).map((f, idx) => (
                  <li key={idx}><strong>{f.factor} ({f.impact}):</strong> {f.detail}</li>
                ))}
              </ul>
              {whatIf && (
                <div className="alert alert-info" style={{ marginTop: 12, marginBottom: 0 }}>
                  <strong>What-If Risk Mitigation Simulation:</strong> Mitigating controllable risk factors reduces the score from{' '}
                  <strong>{whatIf.baseline.risk_score}</strong> to <strong>{whatIf.mitigated.risk_score}</strong>{' '}
                  (<strong>{whatIf.risk_score_reduction >= 0 ? `-${whatIf.risk_score_reduction}` : `+${Math.abs(whatIf.risk_score_reduction)}`} pts</strong>).
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginTop: 0 }}>Persisted Underwriting Risk Assessments</h3>
        {loading ? (
          <div>Loading assessments...</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Category</th>
                  <th>Score</th>
                  <th>Band</th>
                  <th>Explanation</th>
                  <th>Date</th>
                </tr>
              </thead>
              <tbody>
                {assessments.map((r) => (
                  <tr key={r.id}>
                    <td><span className="badge badge-teal">{r.category_code}</span></td>
                    <td><strong>{r.risk_score}/100</strong></td>
                    <td><StatusBadge status={r.risk_category} /></td>
                    <td style={{ fontSize: '0.85rem' }}>{r.explanation}</td>
                    <td style={{ fontSize: '0.82rem' }}>{new Date(r.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </PortalLayout>
  );
}
