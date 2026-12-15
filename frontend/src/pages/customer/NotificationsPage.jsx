import React, { useEffect, useState } from 'react';
import { Bell, CheckCheck } from 'lucide-react';
import { PortalLayout } from '../../components/Layout';
import api from '../../services/api';

export default function NotificationsPage() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [unreadOnly, setUnreadOnly] = useState(false);
  const [typeFilter, setTypeFilter] = useState('');

  const loadNotifications = () => {
    setLoading(true);
    const params = new URLSearchParams();
    if (unreadOnly) params.set('unread', 'true');
    if (typeFilter) params.set('type', typeFilter);
    const q = params.toString() ? `?${params.toString()}` : '';
    api
      .get(`/notifications/${q}`)
      .then((res) => setItems(res.data?.results || res.data || []))
      .catch(() => {})
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadNotifications();
  }, [unreadOnly, typeFilter]);

  const markRead = async (id) => {
    await api.post(`/notifications/${id}/read/`);
    loadNotifications();
  };

  const markAllRead = async () => {
    await api.post('/notifications/read-all/');
    loadNotifications();
  };

  return (
    <PortalLayout role="CUSTOMER">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: 12, marginBottom: 20 }}>
        <div>
          <h1 style={{ margin: 0, color: 'var(--navy-900)', display: 'flex', alignItems: 'center', gap: 10 }}>
            <Bell size={24} color="var(--teal-600)" />
            Notifications
          </h1>
          <p style={{ margin: '4px 0 0', color: 'var(--slate-600)' }}>
            In-app policy, simulated payment, renewal, and claim status alerts.
          </p>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10, flexWrap: 'wrap' }}>
          <select
            aria-label="Filter notifications by type"
            className="form-control"
            style={{ width: 150 }}
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value)}
          >
            <option value="">All Types</option>
            <option value="POLICY">Policy</option>
            <option value="PAYMENT">Payment</option>
            <option value="CLAIM">Claim</option>
            <option value="RENEWAL">Renewal</option>
          </select>
          <label style={{ display: 'flex', alignItems: 'center', gap: 6, fontSize: '0.88rem', cursor: 'pointer' }}>
            <input type="checkbox" checked={unreadOnly} onChange={(e) => setUnreadOnly(e.target.checked)} />
            Unread Only
          </label>
          <button type="button" className="btn btn-outline btn-sm" onClick={markAllRead}>
            <CheckCheck size={15} /> Mark All Read
          </button>
        </div>
      </div>

      {loading ? (
        <div className="card">Loading notifications...</div>
      ) : items.length === 0 ? (
        <div className="empty-state">You have no notifications right now.</div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
          {items.map((n) => (
            <div
              key={n.id}
              className="card"
              style={{
                borderLeft: n.is_read ? '4px solid var(--slate-200)' : '4px solid var(--teal-600)',
                background: n.is_read ? 'var(--white)' : 'var(--teal-50)',
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
                <div>
                  <span className="badge badge-teal" style={{ marginRight: 8 }}>{n.notification_type}</span>
                  <strong>{n.title}</strong>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                  <span style={{ fontSize: '0.8rem', color: 'var(--slate-600)' }}>
                    {new Date(n.created_at).toLocaleString()}
                  </span>
                  {!n.is_read && (
                    <button type="button" className="btn btn-outline btn-sm" onClick={() => markRead(n.id)}>
                      Mark Read
                    </button>
                  )}
                </div>
              </div>
              <p style={{ margin: '8px 0 0', color: 'var(--slate-700)' }}>{n.message}</p>
            </div>
          ))}
        </div>
      )}
    </PortalLayout>
  );
}
