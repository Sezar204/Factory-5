import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface AuditLog {
  id: string;
  factory_id: string;
  user_id: string;
  user_roles: string[];
  action: string;
  entity_type: string;
  entity_id: string;
  old_value?: any;
  new_value?: any;
  changes?: any;
  timestamp: string;
  metadata: any;
}

interface EntityVersion {
  id: string;
  entity_type: string;
  entity_id: string;
  version: number;
  snapshot: any;
  changes?: any;
  changed_by: string;
  change_reason?: string;
  created_at: string;
}

export default function AuditPage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [logs, setLogs] = useState<AuditLog[]>([]);
  const [versions, setVersions] = useState<EntityVersion[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'logs' | 'versions'>('logs');
  const [filterEntityType, setFilterEntityType] = useState('');
  const [filterAction, setFilterAction] = useState('');

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    if (!token) {
      setError('No authentication token found. Please login again.');
      setLoading(false);
      return;
    }

    const url = `http://localhost:8001/api/v1/factories/${factoryId}/audit/logs?limit=100`;
    fetch(url, {
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    })
      .then(res => {
        if (!res.ok) {
          if (res.status === 401) {
            throw new Error('Session expired. Please login again.');
          }
          throw new Error('Failed to fetch audit logs');
        }
        return res.json();
      })
      .then(data => {
        setLogs(data.items || []);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId]);

  const getActionColor = (action: string) => {
    switch (action) {
      case 'POST': return '#22c55e';
      case 'PUT': return '#3b82f6';
      case 'PATCH': return '#8b5cf6';
      case 'DELETE': return '#ef4444';
      default: return '#64748b';
    }
  };

  const getEntityTypeLabel = (type: string) => {
    const labels: Record<string, string> = {
      'inventory': '📦 Inventory',
      'production': '🏭 Production',
      'sales': '📈 Sales',
      'purchasing': '🛒 Purchasing',
      'maintenance': '🔧 Maintenance',
      'decisions': '🧠 Decisions',
      'rules': '⚙️ Rules',
      'alerts': '🔔 Alerts',
      'reports': '📋 Reports',
    };
    return labels[type] || type;
  };

  const formatDate = (dateStr: string) => {
    return new Date(dateStr).toLocaleString();
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <h2>⏳ Loading audit logs...</h2>
      </div>
    );
  }

  if (error) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: '#ef4444' }}>
        <h2>❌ Error: {error}</h2>
        <button
          style={{
            marginTop: '1rem',
            padding: '0.5rem 1.5rem',
            background: '#2563eb',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer'
          }}
          onClick={() => navigate('/login')}
        >
          Go to Login
        </button>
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
          <h1 style={{ fontSize: '2rem', margin: 0 }}>📋 Audit & Versioning</h1>
          <p style={{ color: '#64748b' }}>
            {logs.length} audit logs · {versions.length} versions
          </p>
        </div>
      </div>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '2rem', borderBottom: '2px solid #e2e8f0', paddingBottom: '0.5rem' }}>
        <button
          style={{
            padding: '0.5rem 1.5rem',
            background: activeTab === 'logs' ? '#2563eb' : 'transparent',
            color: activeTab === 'logs' ? 'white' : '#0f172a',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => setActiveTab('logs')}
        >
          📋 Audit Logs ({logs.length})
        </button>
        <button
          style={{
            padding: '0.5rem 1.5rem',
            background: activeTab === 'versions' ? '#2563eb' : 'transparent',
            color: activeTab === 'versions' ? 'white' : '#0f172a',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => setActiveTab('versions')}
        >
          📚 Versions ({versions.length})
        </button>
      </div>

      {/* Audit Logs */}
      {activeTab === 'logs' && (
        <>
          {/* Filters */}
          <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
            <select
              value={filterEntityType}
              onChange={(e) => setFilterEntityType(e.target.value)}
              style={{
                padding: '0.5rem 1rem',
                borderRadius: '6px',
                border: '1px solid #e2e8f0',
                background: 'white'
              }}
            >
              <option value="">All Types</option>
              <option value="inventory">📦 Inventory</option>
              <option value="production">🏭 Production</option>
              <option value="sales">📈 Sales</option>
              <option value="purchasing">🛒 Purchasing</option>
              <option value="maintenance">🔧 Maintenance</option>
              <option value="decisions">🧠 Decisions</option>
              <option value="rules">⚙️ Rules</option>
              <option value="alerts">🔔 Alerts</option>
            </select>
            <select
              value={filterAction}
              onChange={(e) => setFilterAction(e.target.value)}
              style={{
                padding: '0.5rem 1rem',
                borderRadius: '6px',
                border: '1px solid #e2e8f0',
                background: 'white'
              }}
            >
              <option value="">All Actions</option>
              <option value="POST">➕ Create</option>
              <option value="PUT">✏️ Update</option>
              <option value="PATCH">📝 Patch</option>
              <option value="DELETE">🗑️ Delete</option>
            </select>
          </div>

          {/* Logs Table */}
          {logs.length === 0 ? (
            <div style={{
              padding: '2rem',
              textAlign: 'center',
              color: '#64748b',
              background: '#f8fafc',
              borderRadius: '12px'
            }}>
              <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📭</div>
              <h3>No audit logs found</h3>
              <p>Try performing some actions (create, update, delete) to see logs here.</p>
            </div>
          ) : (
            <div style={{ overflowX: 'auto' }}>
              <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
                <thead>
                  <tr style={{ background: '#f1f5f9' }}>
                    <th style={{ padding: '0.75rem', textAlign: 'left' }}>Timestamp</th>
                    <th style={{ padding: '0.75rem', textAlign: 'left' }}>User</th>
                    <th style={{ padding: '0.75rem', textAlign: 'left' }}>Action</th>
                    <th style={{ padding: '0.75rem', textAlign: 'left' }}>Entity</th>
                    <th style={{ padding: '0.75rem', textAlign: 'left' }}>Entity ID</th>
                    <th style={{ padding: '0.75rem', textAlign: 'left' }}>Details</th>
                  </tr>
                </thead>
                <tbody>
                  {logs
                    .filter(log => !filterEntityType || log.entity_type === filterEntityType)
                    .filter(log => !filterAction || log.action === filterAction)
                    .map((log) => (
                      <tr key={log.id}>
                        <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontSize: '0.8rem' }}>
                          {formatDate(log.timestamp)}
                        </td>
                        <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                          {log.user_id}
                          <div style={{ fontSize: '0.7rem', color: '#64748b' }}>
                            {log.user_roles.join(', ')}
                          </div>
                        </td>
                        <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                          <span style={{
                            padding: '0.2rem 0.6rem',
                            borderRadius: '999px',
                            fontSize: '0.7rem',
                            fontWeight: 'bold',
                            background: getActionColor(log.action),
                            color: 'white'
                          }}>
                            {log.action}
                          </span>
                        </td>
                        <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                          {getEntityTypeLabel(log.entity_type)}
                        </td>
                        <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontSize: '0.8rem' }}>
                          {log.entity_id || '-'}
                        </td>
                        <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                          {log.changes && Object.keys(log.changes).length > 0 && (
                            <button
                              style={{
                                padding: '0.15rem 0.5rem',
                                background: '#3b82f6',
                                color: 'white',
                                border: 'none',
                                borderRadius: '4px',
                                cursor: 'pointer',
                                fontSize: '0.7rem'
                              }}
                              onClick={() => {
                                const changes = Object.entries(log.changes || {})
                                  .map(([key, value]: [string, any]) => `${key}: ${value.old} → ${value.new}`)
                                  .join('\n');
                                alert(`Changes:\n${changes}`);
                              }}
                            >
                              View Changes
                            </button>
                          )}
                          {!log.changes && (
                            <span style={{ color: '#94a3b8', fontSize: '0.7rem' }}>No changes</span>
                          )}
                        </td>
                      </tr>
                    ))}
                </tbody>
              </table>
            </div>
          )}
        </>
      )}

      {/* Versions */}
      {activeTab === 'versions' && (
        <div style={{
          padding: '1.5rem',
          background: 'white',
          borderRadius: '12px',
          boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
          textAlign: 'center',
          color: '#64748b'
        }}>
          <div style={{ fontSize: '2rem', marginBottom: '1rem' }}>📚</div>
          <h3>Versioning System</h3>
          <p>Version history is tracked automatically for all entities.</p>
          <p style={{ fontSize: '0.875rem', marginTop: '0.5rem' }}>
            Use the audit logs above to see changes and versions.
          </p>
        </div>
      )}
    </div>
  );
}