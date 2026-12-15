import React, { useEffect, useState } from 'react';
import { PortalLayout } from '../../components/Layout';
import api from '../../services/api';

export default function AdminAuditLogsPage() {
  const [logs, setLogs] = useState([]);
  const [actionFilter, setActionFilter] = useState('');
  const [loading, setLoading] = useState(true);

  const loadLogs = (action = '') => {
    setLoading(true);
    const q = action ? `?action=${encodeURIComponent(action)}` : '';
    api
      .get(`/analytics/audit-logs/${q}`)
      .then((res) => setLogs(res.data?.results || res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadLogs();
  }, []);

  return (
    <PortalLayout role="ADMIN">
      <h1 style={{ marginTop: 0, color: 'var(--navy-900)' }}>Security &amp; Operational Audit Logs</h1>
      <div className="card" style={{ marginBottom: 18 }}>
        <form
          onSubmit={(e) => {
            e.preventDefault();
            loadLogs(actionFilter);
          }}
          style={{ display: 'flex', gap: 10 }}
        >
          <input
            aria-label="Filter audit logs by action"
            className="form-control"
            placeholder="Filter by action (e.g. CLAIM_SUBMITTED, ADMIN_CLAIM_REVIEWED, USER_LOGIN)..."
            value={actionFilter}
            onChange={(e) => setActionFilter(e.target.value)}
          />
          <button type="submit" className="btn btn-primary">Filter</button>
          {actionFilter && (
            <button
              type="button"
              className="btn btn-outline"
              onClick={() => {
                setActionFilter('');
                loadLogs('');
              }}
            >
              Clear
            </button>
          )}
          <span className="badge badge-teal" style={{ alignSelf: 'center', whiteSpace: 'nowrap' }}>
            {logs.length} event(s)
          </span>
        </form>
      </div>

      {loading ? (
        <div className="card">Loading audit logs...</div>
      ) : (
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Timestamp</th>
                <th>Actor</th>
                <th>Role</th>
                <th>Action</th>
                <th>Entity</th>
                <th>Details</th>
              </tr>
            </thead>
            <tbody>
              {logs.map((l) => (
                <tr key={l.id}>
                  <td style={{ fontSize: '0.82rem' }}>{new Date(l.created_at).toLocaleString()}</td>
                  <td>{l.actor_username || 'SYSTEM'}</td>
                  <td><span className="badge badge-teal">{l.actor_role}</span></td>
                  <td><strong>{l.action}</strong></td>
                  <td>{l.entity_type} #{l.entity_id}</td>
                  <td style={{ fontSize: '0.82rem', maxWidth: 320, wordBreak: 'break-word' }}>
                    <code>{JSON.stringify(l.details)}</code>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </PortalLayout>
  );
}
