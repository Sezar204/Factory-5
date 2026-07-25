import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface Alert {
  id: string;
  factory_id: string;
  type: string;
  title: string;
  description: string;
  severity: 'high' | 'medium' | 'low';
  status: 'active' | 'acknowledged' | 'resolved';
  createdAt: string;
  source: string;
  actions: string[];
}

export default function AlertsPage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<string>('all');

  useEffect(() => {
    const url = filter === 'all'
      ? `http://localhost:8001/api/v1/factories/${factoryId}/alerts`
      : `http://localhost:8001/api/v1/factories/${factoryId}/alerts?status=${filter}`;
    
    fetch(url)
      .then(res => {
        if (!res.ok) throw new Error('Failed to fetch alerts');
        return res.json();
      })
      .then(data => {
        setAlerts(data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId, filter]);

  const handleAcknowledge = async (alertId: string) => {
    try {
      const response = await fetch(
        `http://localhost:8001/api/v1/factories/${factoryId}/alerts/${alertId}/acknowledge`,
        { method: 'POST' }
      );
      if (!response.ok) throw new Error('Failed to acknowledge alert');
      setAlerts(alerts.map(a => 
        a.id === alertId ? { ...a, status: 'acknowledged' } : a
      ));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to acknowledge alert');
    }
  };

  const handleResolve = async (alertId: string) => {
    try {
      const response = await fetch(
        `http://localhost:8001/api/v1/factories/${factoryId}/alerts/${alertId}/resolve`,
        { method: 'POST' }
      );
      if (!response.ok) throw new Error('Failed to resolve alert');
      setAlerts(alerts.map(a => 
        a.id === alertId ? { ...a, status: 'resolved' } : a
      ));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to resolve alert');
    }
  };

  const handleDelete = async (alertId: string) => {
    if (!window.confirm('Are you sure you want to delete this alert?')) return;
    try {
      const response = await fetch(
        `http://localhost:8001/api/v1/factories/${factoryId}/alerts/${alertId}`,
        { method: 'DELETE' }
      );
      if (!response.ok) throw new Error('Failed to delete alert');
      setAlerts(alerts.filter(a => a.id !== alertId));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete alert');
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'high': return '#ef4444';
      case 'medium': return '#f59e0b';
      case 'low': return '#22c55e';
      default: return '#64748b';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return '#ef4444';
      case 'acknowledged': return '#f59e0b';
      case 'resolved': return '#22c55e';
      default: return '#64748b';
    }
  };

  const getTypeIcon = (type: string) => {
    switch (type) {
      case 'inventory': return '📦';
      case 'production': return '🏭';
      case 'maintenance': return '🔧';
      case 'quality': return '✅';
      default: return '🔔';
    }
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <h2>⏳ Loading alerts...</h2>
      </div>
    );
  }

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
      <button
        style={{
          background: 'none',
          border: 'none',
          color: '#2563eb',
          cursor: 'pointer',
          fontSize: '1rem',
          marginBottom: '1.5rem'
        }}
        onClick={() => navigate(`/factory/${factoryId}`)}
      >
        ← Back to Factory
      </button>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <div>
          <h1 style={{ fontSize: '2rem', margin: 0 }}>🔔 Alerts</h1>
          <p style={{ color: '#64748b' }}>
            {alerts.filter(a => a.status === 'active').length} active alerts
          </p>
        </div>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <select
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
            style={{
              padding: '0.5rem 1rem',
              borderRadius: '6px',
              border: '1px solid #e2e8f0',
              background: 'white'
            }}
          >
            <option value="all">All</option>
            <option value="active">Active</option>
            <option value="acknowledged">Acknowledged</option>
            <option value="resolved">Resolved</option>
          </select>
        </div>
      </div>

      {error && (
        <div style={{
          padding: '1rem',
          borderRadius: '8px',
          background: '#fee2e2',
          color: '#991b1b',
          marginBottom: '1.5rem'
        }}>
          ❌ {error}
          <button
            style={{
              marginLeft: '1rem',
              background: 'none',
              border: 'none',
              color: '#991b1b',
              textDecoration: 'underline',
              cursor: 'pointer'
            }}
            onClick={() => setError(null)}
          >
            Dismiss
          </button>
        </div>
      )}

      {alerts.length === 0 ? (
        <div style={{
          padding: '3rem',
          textAlign: 'center',
          background: '#f8fafc',
          borderRadius: '12px',
          color: '#64748b'
        }}>
          <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>✅</div>
          <h3>No alerts found</h3>
          <p>All clear! No alerts match your filter.</p>
        </div>
      ) : (
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {alerts.map((alert) => (
            <div
              key={alert.id}
              style={{
                padding: '1.5rem',
                background: 'white',
                borderRadius: '12px',
                boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
                borderLeft: `4px solid ${getSeverityColor(alert.severity)}`,
                opacity: alert.status === 'resolved' ? 0.6 : 1
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start' }}>
                <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'start' }}>
                  <span style={{ fontSize: '1.5rem' }}>{getTypeIcon(alert.type)}</span>
                  <div>
                    <h3 style={{ margin: 0, fontSize: '1rem' }}>{alert.title}</h3>
                    <p style={{ margin: '0.25rem 0 0 0', color: '#475569', fontSize: '0.875rem' }}>
                      {alert.description}
                    </p>
                    <div style={{ display: 'flex', gap: '0.75rem', marginTop: '0.5rem', fontSize: '0.75rem', color: '#64748b' }}>
                      <span>Source: {alert.source}</span>
                      <span>•</span>
                      <span>{new Date(alert.createdAt).toLocaleString()}</span>
                    </div>
                  </div>
                </div>
                <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                  <span style={{
                    padding: '0.2rem 0.6rem',
                    borderRadius: '999px',
                    fontSize: '0.7rem',
                    fontWeight: 'bold',
                    background: getSeverityColor(alert.severity),
                    color: 'white'
                  }}>
                    {alert.severity}
                  </span>
                  <span style={{
                    padding: '0.2rem 0.6rem',
                    borderRadius: '999px',
                    fontSize: '0.7rem',
                    fontWeight: 'bold',
                    background: getStatusColor(alert.status),
                    color: 'white'
                  }}>
                    {alert.status}
                  </span>
                </div>
              </div>
              <div style={{ display: 'flex', gap: '0.5rem', marginTop: '1rem', flexWrap: 'wrap' }}>
                {alert.status === 'active' && (
                  <button
                    style={{
                      padding: '0.3rem 0.8rem',
                      background: '#f59e0b',
                      color: 'white',
                      border: 'none',
                      borderRadius: '4px',
                      cursor: 'pointer',
                      fontSize: '0.8rem'
                    }}
                    onClick={() => handleAcknowledge(alert.id)}
                  >
                    Acknowledge
                  </button>
                )}
                {alert.status !== 'resolved' && (
                  <button
                    style={{
                      padding: '0.3rem 0.8rem',
                      background: '#22c55e',
                      color: 'white',
                      border: 'none',
                      borderRadius: '4px',
                      cursor: 'pointer',
                      fontSize: '0.8rem'
                    }}
                    onClick={() => handleResolve(alert.id)}
                  >
                    Resolve
                  </button>
                )}
                <button
                  style={{
                    padding: '0.3rem 0.8rem',
                    background: '#3b82f6',
                    color: 'white',
                    border: 'none',
                    borderRadius: '4px',
                    cursor: 'pointer',
                    fontSize: '0.8rem'
                  }}
                  onClick={() => window.alert(`📋 Viewing alert ${alert.id}...`)}
                >
                  View
                </button>
                <button
                  style={{
                    padding: '0.3rem 0.8rem',
                    background: '#ef4444',
                    color: 'white',
                    border: 'none',
                    borderRadius: '4px',
                    cursor: 'pointer',
                    fontSize: '0.8rem'
                  }}
                  onClick={() => handleDelete(alert.id)}
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}