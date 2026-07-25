import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  LineChart,
  Line,
} from 'recharts';

interface ProductionLine {
  id: number;
  line: string;
  target: number;
  actual: number;
  efficiency: number;
}

interface DailyData {
  day: string;
  production: number;
  target: number;
}

export default function ProductionPage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [lines, setLines] = useState<ProductionLine[]>([]);
  const [daily, setDaily] = useState<DailyData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      fetch(`http://localhost:8001/api/v1/factories/${factoryId}/production/lines`),
      fetch(`http://localhost:8001/api/v1/factories/${factoryId}/production/daily`),
    ])
      .then(async ([linesRes, dailyRes]) => {
        if (!linesRes.ok || !dailyRes.ok) throw new Error('Failed to fetch production data');
        const linesData = await linesRes.json();
        const dailyData = await dailyRes.json();
        setLines(linesData);
        setDaily(dailyData);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId]);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center' }}>⏳ Loading production...</div>;
  if (error) return <div style={{ padding: '2rem', textAlign: 'center', color: '#ef4444' }}>❌ Error: {error}</div>;

  const totalOutput = lines.reduce((sum, item) => sum + item.actual, 0);
  const avgEfficiency = Math.round(lines.reduce((sum, item) => sum + item.efficiency, 0) / lines.length);

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
      <button
        style={{ background: 'none', border: 'none', color: '#2563eb', cursor: 'pointer', fontSize: '1rem', marginBottom: '1.5rem' }}
        onClick={() => navigate(`/factory/${factoryId}`)}
      >
        ← Back to Factory
      </button>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '2rem', margin: 0 }}>🏭 Production</h1>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button
            style={{ padding: '0.75rem 1.5rem', background: '#22c55e', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}
            onClick={() => navigate(`/factory/${factoryId}/import`)}
          >
            + New Order
          </button>
          <button
            style={{ padding: '0.75rem 1.5rem', background: '#8b5cf6', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}
            onClick={() => alert('📊 Production Report\n\nTotal Output: ' + totalOutput + '\nEfficiency: ' + avgEfficiency + '%')}
          >
            📊 Report
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '1rem', marginBottom: '2rem' }}>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Total Output</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>{totalOutput.toLocaleString()}</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Avg Efficiency</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>{avgEfficiency}%</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Active Orders</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>12</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>OEE</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>82%</div>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(500px, 1fr))', gap: '1.5rem', marginBottom: '2rem' }}>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <h3>Line Performance</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={lines}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="line" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="target" fill="#94a3b8" name="Target" />
              <Bar dataKey="actual" fill="#3b82f6" name="Actual" />
            </BarChart>
          </ResponsiveContainer>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <h3>Daily Production</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={daily}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="day" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="production" stroke="#3b82f6" strokeWidth={2} name="Production" />
              <Line type="monotone" dataKey="target" stroke="#94a3b8" strokeWidth={2} strokeDasharray="5 5" name="Target" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
        <h3>📊 Line Efficiency</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#f1f5f9' }}>
                <th>Line</th><th>Target</th><th>Actual</th><th>Efficiency</th><th>Status</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {lines.map((item) => (
                <tr key={item.id}>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontWeight: 'bold' }}>{item.line}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{item.target}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{item.actual}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{item.efficiency}%</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem', borderRadius: '999px', fontSize: '0.75rem',
                      background: item.efficiency >= 90 ? '#dcfce7' : '#fef3c7',
                      color: item.efficiency >= 90 ? '#166534' : '#92400e'
                    }}>
                      {item.efficiency >= 90 ? '✅ On Target' : '⚠️ Below Target'}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <button
                      style={{ padding: '0.2rem 0.6rem', background: '#3b82f6', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem' }}
                      onClick={() => alert('🔧 Viewing details for ' + item.line + '...')}
                    >
                      View
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}