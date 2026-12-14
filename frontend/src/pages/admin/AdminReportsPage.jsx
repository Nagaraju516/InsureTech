import React, { useEffect, useState } from 'react';
import { Download } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import api from '../../services/api';

export default function AdminReportsPage() {
  const [reportType, setReportType] = useState('policies');
  const [report, setReport] = useState(null);
  const [ratings, setRatings] = useState([]);

  const loadReport = (type = reportType) => {
    api
      .get(`/analytics/reports/?report_type=${type}&export=json`)
      .then((res) => setReport(res.data))
      .catch(() => {});
  };

  const loadRatings = () => {
    api
      .get('/analytics/ratings/?include_moderated=true')
      .then((res) => setRatings(res.data?.reviews || []))
      .catch(() => {});
  };

  useEffect(() => {
    loadReport(reportType);
  }, [reportType]);

  useEffect(() => {
    loadRatings();
  }, []);

  const downloadCsv = async () => {
    const res = await api.get(`/analytics/reports/?report_type=${reportType}&export=csv`, {
      responseType: 'blob',
    });
    const url = window.URL.createObjectURL(new Blob([res.data]));
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `insuretech_${reportType}_report.csv`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);
  };

  const toggleModerate = async (r) => {
    await api.patch(`/analytics/ratings/${r.id}/moderate/`, {
      is_moderated_hidden: !r.is_moderated_hidden,
      moderation_reason: !r.is_moderated_hidden ? 'Moderated by administrator' : '',
    });
    loadRatings();
  };

  return (
    <PortalLayout role="ADMIN">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 20 }}>
        <h1 style={{ margin: 0, color: 'var(--navy-900)' }}>Reports &amp; Feedback Moderation</h1>
        <div style={{ display: 'flex', gap: 10 }}>
          <select className="form-control" style={{ width: 180 }} value={reportType} onChange={(e) => setReportType(e.target.value)}>
            <option value="policies">Policies Report</option>
            <option value="claims">Claims Report</option>
            <option value="payments">Payments Report</option>
            <option value="fraud">Fraud Alerts Report</option>
          </select>
          <button type="button" className="btn btn-teal btn-sm" onClick={downloadCsv}>
            <Download size={14} /> Export CSV
          </button>
        </div>
      </div>

      {report && (
        <div className="card" style={{ marginBottom: 24 }}>
          <h3 style={{ marginTop: 0 }}>Preview: {report.report_type.toUpperCase()} ({report.count} rows)</h3>
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  {(report.headers || []).map((h, i) => (
                    <th key={i}>{h}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {(report.rows || []).map((row, idx) => (
                  <tr key={idx}>
                    {row.map((cell, cIdx) => (
                      <td key={cIdx}>{cell}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      <div className="card">
        <h3 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Customer Ratings &amp; Feedback Moderation (1–10)</h3>
        {ratings.length === 0 ? (
          <div className="empty-state">No ratings have been submitted by customers yet.</div>
        ) : (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>User</th>
                  <th>Score</th>
                  <th>Feedback</th>
                  <th>Visibility</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                {ratings.map((r) => (
                  <tr key={r.id}>
                    <td>{r.user_full_name}</td>
                    <td><strong>{r.rating}/10</strong></td>
                    <td>{r.feedback}</td>
                    <td>{r.is_moderated_hidden ? 'Hidden by Admin' : 'Visible'}</td>
                    <td>
                      <button type="button" className="btn btn-outline btn-sm" onClick={() => toggleModerate(r)}>
                        {r.is_moderated_hidden ? 'Restore' : 'Hide'}
                      </button>
                    </td>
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
