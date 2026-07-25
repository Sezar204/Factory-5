import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface FactoryStatus {
  overall_health: string;
  sales_status: string;
  production_status: string;
  inventory_status: string;
  purchasing_status: string;
  maintenance_status: string;
}

interface Factory {
  id: string;
  name: string;
  code: string;
  description?: string;
  status: FactoryStatus;
  data_quality_score: number;
  last_import?: string;
  last_backup?: string;
  is_active: boolean;
}

export default function FactoryWorkspace() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [factory, setFactory] = useState<Factory | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    fetch(`http://localhost:8001/api/v1/factories/${factoryId}`, {
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
      .then(res => {
        if (!res.ok) throw new Error('Factory not found');
        return res.json();
      })
      .then(data => {
        setFactory(data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId]);

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <h2>⏳ Loading factory...</h2>
      </div>
    );
  }

  if (error || !factory) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: '#ef4444' }}>
        <h2>❌ Error: {error || 'Factory not found'}</h2>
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
          onClick={() => navigate('/')}
        >
          ← Back to Factory Hub
        </button>
      </div>
    );
  }

  const isHealthy = factory.status.overall_health === 'Healthy';

  return (
    <div style={{ padding: '2rem', maxWidth: '1200px', margin: '0 auto' }}>
      {/* Header */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <div>
          <button
            style={{
              background: 'none',
              border: 'none',
              color: '#2563eb',
              cursor: 'pointer',
              fontSize: '1rem',
              marginBottom: '0.5rem'
            }}
            onClick={() => navigate('/')}
          >
            ← Back to Factory Hub
          </button>
          <h1 style={{ fontSize: '2rem', margin: 0 }}>{factory.name}</h1>
          <p style={{ color: '#64748b' }}>Code: {factory.code}</p>
        </div>
        <span style={{
          padding: '0.5rem 1rem',
          borderRadius: '999px',
          fontSize: '0.875rem',
          fontWeight: 'bold',
          background: isHealthy ? '#22c55e' : '#eab308',
          color: 'white'
        }}>
          {factory.status.overall_health}
        </span>
      </div>

      {/* Quick Stats */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
        gap: '1rem',
        marginBottom: '2rem'
      }}>
        <div style={{ padding: '1rem', background: '#f8fafc', borderRadius: '8px' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Data Quality</div>
          <div style={{ fontSize: '1.5rem', fontWeight: 'bold' }}>{factory.data_quality_score}%</div>
        </div>
        <div style={{ padding: '1rem', background: '#f8fafc', borderRadius: '8px' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Last Import</div>
          <div style={{ fontSize: '1rem', fontWeight: 'bold' }}>
            {factory.last_import ? new Date(factory.last_import).toLocaleDateString() : 'N/A'}
          </div>
        </div>
        <div style={{ padding: '1rem', background: '#f8fafc', borderRadius: '8px' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Last Backup</div>
          <div style={{ fontSize: '1rem', fontWeight: 'bold' }}>
            {factory.last_backup ? new Date(factory.last_backup).toLocaleDateString() : 'N/A'}
          </div>
        </div>
      </div>

      {/* Status Indicators */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
        gap: '1rem',
        marginBottom: '2rem'
      }}>
        <div style={{ padding: '1rem', border: '1px solid #e2e8f0', borderRadius: '8px' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>📊 Sales</div>
          <div style={{ fontWeight: 'bold' }}>{factory.status.sales_status}</div>
        </div>
        <div style={{ padding: '1rem', border: '1px solid #e2e8f0', borderRadius: '8px' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>🏭 Production</div>
          <div style={{ fontWeight: 'bold' }}>{factory.status.production_status}</div>
        </div>
        <div style={{ padding: '1rem', border: '1px solid #e2e8f0', borderRadius: '8px' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>📦 Inventory</div>
          <div style={{ fontWeight: 'bold' }}>{factory.status.inventory_status}</div>
        </div>
        <div style={{ padding: '1rem', border: '1px solid #e2e8f0', borderRadius: '8px' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>🛒 Purchasing</div>
          <div style={{ fontWeight: 'bold' }}>{factory.status.purchasing_status}</div>
        </div>
        <div style={{ padding: '1rem', border: '1px solid #e2e8f0', borderRadius: '8px' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>🔧 Maintenance</div>
          <div style={{ fontWeight: 'bold' }}>{factory.status.maintenance_status}</div>
        </div>
      </div>

      {/* Modules Grid */}
      <div style={{ marginBottom: '2rem' }}>
        <h2 style={{ fontSize: '1.25rem', marginBottom: '1rem' }}>📦 Factory Modules</h2>
        <div style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
          gap: '1rem'
        }}>
          {/* Dashboard */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/dashboard`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📊</div>
            <div style={{ fontWeight: 'bold' }}>Dashboard</div>
          </div>

          {/* Import Data */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/import`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📥</div>
            <div style={{ fontWeight: 'bold' }}>Import</div>
          </div>

          {/* Operational Model */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/operational-model`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🧠</div>
            <div style={{ fontWeight: 'bold' }}>Operational Model</div>
          </div>

          {/* Rules Engine */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/rules`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>⚙️</div>
            <div style={{ fontWeight: 'bold' }}>Rules Engine</div>
          </div>

          {/* Decisions */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/decisions`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🧠</div>
            <div style={{ fontWeight: 'bold' }}>Decisions</div>
          </div>

          {/* AI Advisor */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/ai-advisor`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🤖</div>
            <div style={{ fontWeight: 'bold' }}>AI Advisor</div>
          </div>

          {/* Inventory */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/inventory`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📦</div>
            <div style={{ fontWeight: 'bold' }}>Inventory</div>
          </div>

          {/* Master Data */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/master-data`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🗃</div>
            <div style={{ fontWeight: 'bold' }}>Master Data</div>
          </div>

          {/* Production */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/production`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🏭</div>
            <div style={{ fontWeight: 'bold' }}>Production</div>
          </div>

          {/* Sales */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/sales`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📈</div>
            <div style={{ fontWeight: 'bold' }}>Sales</div>
          </div>

          {/* Purchasing */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/purchasing`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🛒</div>
            <div style={{ fontWeight: 'bold' }}>Purchasing</div>
          </div>

          {/* Maintenance */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/maintenance`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🔧</div>
            <div style={{ fontWeight: 'bold' }}>Maintenance</div>
          </div>

          {/* Reports */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/reports`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📋</div>
            <div style={{ fontWeight: 'bold' }}>Reports</div>
          </div>

          {/* Advanced Reports */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/advanced-reports`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📊</div>
            <div style={{ fontWeight: 'bold' }}>Advanced Reports</div>
          </div>

          {/* Alerts */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/alerts`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🔔</div>
            <div style={{ fontWeight: 'bold' }}>Alerts</div>
          </div>

          {/* Audit */}
          <div
            style={{
              padding: '1.5rem',
              background: 'white',
              border: '1px solid #e2e8f0',
              borderRadius: '8px',
              cursor: 'pointer',
              transition: 'box-shadow 0.2s, transform 0.2s',
              textAlign: 'center'
            }}
            onMouseEnter={(e) => {
              e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.1)';
              e.currentTarget.style.transform = 'translateY(-2px)';
            }}
            onMouseLeave={(e) => {
              e.currentTarget.style.boxShadow = 'none';
              e.currentTarget.style.transform = 'translateY(0)';
            }}
            onClick={() => navigate(`/factory/${factoryId}/audit`)}
          >
            <div style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>📋</div>
            <div style={{ fontWeight: 'bold' }}>Audit</div>
          </div>
        </div>
      </div>
    </div>
  );
}