import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  PieChart,
  Pie,
  Cell
} from 'recharts';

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

const salesData = [
  { month: 'Jan', sales: 4000, target: 4200 },
  { month: 'Feb', sales: 4500, target: 4300 },
  { month: 'Mar', sales: 4800, target: 4500 },
  { month: 'Apr', sales: 5200, target: 4800 },
  { month: 'May', sales: 5600, target: 5200 },
  { month: 'Jun', sales: 5900, target: 5600 },
];

const productionData = [
  { name: 'Line 1', value: 85 },
  { name: 'Line 2', value: 72 },
  { name: 'Line 3', value: 90 },
  { name: 'Line 4', value: 65 },
];

const COLORS = ['#22c55e', '#eab308', '#3b82f6', '#ef4444'];

export default function FactoryDashboard() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [factory, setFactory] = useState<Factory | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const token = localStorage.getItem('access_token');
    const headers: HeadersInit = token ? { 'Authorization': `Bearer ${token}` } : {};
    fetch(`http://localhost:8001/api/v1/factories/${factoryId}`, { headers })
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
        <h2>⏳ Loading dashboard...</h2>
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
          onClick={() => navigate(`/factory/${factoryId}`)}
        >
          ← Back to Factory
        </button>
      </div>
    );
  }

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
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
            onClick={() => navigate(`/factory/${factoryId}`)}
          >
            ← Back to Factory
          </button>
          <h1 style={{ fontSize: '2rem', margin: 0 }}>📊 {factory.name} Dashboard</h1>
        </div>
        <span style={{
          padding: '0.5rem 1rem',
          borderRadius: '999px',
          fontSize: '0.875rem',
          fontWeight: 'bold',
          background: factory.status.overall_health === 'Healthy' ? '#22c55e' : '#eab308',
          color: 'white'
        }}>
          {factory.status.overall_health}
        </span>
      </div>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
        gap: '1rem',
        marginBottom: '2rem'
      }}>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>📈 Revenue</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>$1,245,000</div>
          <div style={{ color: '#22c55e', fontSize: '0.875rem' }}>↑ 12% vs last month</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>🏭 Production</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>85%</div>
          <div style={{ color: '#22c55e', fontSize: '0.875rem' }}>↑ 5% vs target</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>📦 Inventory</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>68%</div>
          <div style={{ color: '#eab308', fontSize: '0.875rem' }}>→ Stable</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>✅ Quality</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>96%</div>
          <div style={{ color: '#22c55e', fontSize: '0.875rem' }}>↑ 2% vs last month</div>
        </div>
      </div>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(500px, 1fr))',
        gap: '1.5rem',
        marginBottom: '2rem'
      }}>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <h3 style={{ marginBottom: '1rem' }}>Sales Performance</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={salesData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="month" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="sales" stroke="#2563eb" strokeWidth={2} />
              <Line type="monotone" dataKey="target" stroke="#94a3b8" strokeWidth={2} strokeDasharray="5 5" />
            </LineChart>
          </ResponsiveContainer>
        </div>

        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <h3 style={{ marginBottom: '1rem' }}>Production Line Utilization</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={productionData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="value" fill="#3b82f6">
                {productionData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
        gap: '1rem'
      }}>
        <button
          style={{
            padding: '1rem',
            background: '#2563eb',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => alert('Opening Reports...')}
        >
          📋 View Reports
        </button>
        <button
          style={{
            padding: '1rem',
            background: '#22c55e',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => alert('Opening AI Advisor...')}
        >
          🤖 AI Advisor
        </button>
        <button
          style={{
            padding: '1rem',
            background: '#8b5cf6',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => alert('Opening Decisions...')}
        >
          📌 Decisions
        </button>
        <button
          style={{
            padding: '1rem',
            background: '#f59e0b',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => alert('Opening Alerts...')}
        >
          🔔 Alerts
        </button>
      </div>
    </div>
  );
}