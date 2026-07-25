import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
} from 'recharts';

interface TimeSeriesData {
  timestamp: string;
  value: number;
  unit: string;
}

interface DemandProfile {
  product_id?: string;
  actual_demand: TimeSeriesData[];
  forecast_demand: TimeSeriesData[];
  consumption: TimeSeriesData[];
}

interface SupplyChain {
  inventory: Record<string, number>;
  purchasing: Record<string, number>;
  production: Record<string, number>;
  returns: Record<string, number>;
}

interface CapacityProfile {
  line_id?: string;
  theoretical: number;
  practical: number;
  available: number;
  utilized: number;
}

interface Constraint {
  id: string;
  type: string;
  description: string;
  value: number;
  unit: string;
  severity: string;
  is_active: boolean;
}

interface OperationalModel {
  id: string;
  factory_id: string;
  version: number;
  regenerated_at: string;
  demand_profile: DemandProfile[];
  supply_chain: SupplyChain;
  capacity_profiles: CapacityProfile[];
  constraints: Constraint[];
  overall_health: string;
  data_quality_score: number;
}

const COLORS = ['#22c55e', '#eab308', '#3b82f6', '#ef4444', '#8b5cf6'];

export default function OperationalModelPage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [model, setModel] = useState<OperationalModel | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch(`http://localhost:8001/api/v1/factories/${factoryId}/operational-model`)
      .then(res => {
        if (!res.ok) throw new Error('Failed to load operational model');
        return res.json();
      })
      .then(data => {
        setModel(data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId]);

  // تحويل بيانات الطلب للرسم البياني
  const getDemandChartData = () => {
    if (!model || model.demand_profile.length === 0) return [];
    
    const profile = model.demand_profile[0];
    const allData = [...profile.actual_demand, ...profile.forecast_demand];
    
    // تجميع حسب التاريخ
    const grouped: Record<string, { actual: number; forecast: number }> = {};
    profile.actual_demand.forEach(d => {
      const key = new Date(d.timestamp).toLocaleDateString();
      if (!grouped[key]) grouped[key] = { actual: 0, forecast: 0 };
      grouped[key].actual += d.value;
    });
    profile.forecast_demand.forEach(d => {
      const key = new Date(d.timestamp).toLocaleDateString();
      if (!grouped[key]) grouped[key] = { actual: 0, forecast: 0 };
      grouped[key].forecast += d.value;
    });
    
    return Object.entries(grouped).map(([date, values]) => ({
      date,
      actual: values.actual,
      forecast: values.forecast,
    }));
  };

  // بيانات المخزون للرسم البياني
  const getSupplyData = () => {
    if (!model) return [];
    const { inventory, purchasing, production } = model.supply_chain;
    const allKeys = new Set([...Object.keys(inventory), ...Object.keys(purchasing), ...Object.keys(production)]);
    
    return Array.from(allKeys).map(key => ({
      product: key,
      inventory: inventory[key] || 0,
      purchasing: purchasing[key] || 0,
      production: production[key] || 0,
    }));
  };

  // بيانات الطاقة الإنتاجية
  const getCapacityData = () => {
    if (!model) return [];
    return model.capacity_profiles.map((c, i) => ({
      name: c.line_id ? `Line ${c.line_id}` : `Line ${i + 1}`,
      theoretical: c.theoretical,
      practical: c.practical,
      available: c.available,
      utilized: c.utilized,
    }));
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <h2>⏳ Loading operational model...</h2>
      </div>
    );
  }

  if (error || !model) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center', color: '#ef4444' }}>
        <h2>❌ Error: {error || 'Model not found'}</h2>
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

  const demandData = getDemandChartData();
  const supplyData = getSupplyData();
  const capacityData = getCapacityData();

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
          <h1 style={{ fontSize: '2rem', margin: 0 }}>🧠 Operational Model</h1>
          <p style={{ color: '#64748b' }}>
            Version {model.version} · Updated {new Date(model.regenerated_at).toLocaleString()}
          </p>
        </div>
        <span style={{
          padding: '0.5rem 1rem',
          borderRadius: '999px',
          fontSize: '0.875rem',
          fontWeight: 'bold',
          background: model.overall_health === 'healthy' ? '#22c55e' : '#eab308',
          color: 'white'
        }}>
          {model.overall_health === 'healthy' ? '✅ Healthy' : '⚠️ Warning'}
        </span>
      </div>

      {/* Summary Cards */}
      <div style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))',
        gap: '1rem',
        marginBottom: '2rem'
      }}>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>📈 Total Demand</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>12,450</div>
          <div style={{ color: '#22c55e', fontSize: '0.875rem' }}>↑ 8% vs last month</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>📦 Total Supply</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>15,300</div>
          <div style={{ color: '#22c55e', fontSize: '0.875rem' }}>↑ 5% vs last month</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>🏭 Avg Utilization</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>85%</div>
          <div style={{ color: '#eab308', fontSize: '0.875rem' }}>→ Stable</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>⚠️ Active Constraints</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>
            {model.constraints.filter(c => c.is_active).length}
          </div>
          <div style={{ color: '#ef4444', fontSize: '0.875rem' }}>🔴 Requires attention</div>
        </div>
      </div>

      {/* Demand Chart */}
      {demandData.length > 0 && (
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', marginBottom: '2rem' }}>
          <h3 style={{ marginBottom: '1rem' }}>📊 Demand vs Forecast</h3>
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={demandData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="date" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Line type="monotone" dataKey="actual" stroke="#2563eb" strokeWidth={2} name="Actual" />
              <Line type="monotone" dataKey="forecast" stroke="#94a3b8" strokeWidth={2} strokeDasharray="5 5" name="Forecast" />
            </LineChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Supply Chart */}
      {supplyData.length > 0 && (
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', marginBottom: '2rem' }}>
          <h3 style={{ marginBottom: '1rem' }}>📦 Supply Chain</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={supplyData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="product" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="inventory" fill="#22c55e" name="Inventory" />
              <Bar dataKey="purchasing" fill="#3b82f6" name="On Order" />
              <Bar dataKey="production" fill="#eab308" name="Planned" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Capacity Chart */}
      {capacityData.length > 0 && (
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', marginBottom: '2rem' }}>
          <h3 style={{ marginBottom: '1rem' }}>🏭 Capacity Profile</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={capacityData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis dataKey="name" />
              <YAxis />
              <Tooltip />
              <Legend />
              <Bar dataKey="theoretical" fill="#94a3b8" name="Theoretical" />
              <Bar dataKey="practical" fill="#3b82f6" name="Practical" />
              <Bar dataKey="available" fill="#22c55e" name="Available" />
              <Bar dataKey="utilized" fill="#eab308" name="Utilized" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}

      {/* Constraints */}
      <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
        <h3 style={{ marginBottom: '1rem' }}>⚠️ Active Constraints</h3>
        {model.constraints.filter(c => c.is_active).length === 0 ? (
          <p style={{ color: '#64748b' }}>No active constraints. ✅</p>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
              <thead>
                <tr style={{ background: '#f1f5f9' }}>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Type</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Description</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Value</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Severity</th>
                </tr>
              </thead>
              <tbody>
                {model.constraints.filter(c => c.is_active).map(c => (
                  <tr key={c.id}>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      <span style={{
                        padding: '0.2rem 0.6rem',
                        borderRadius: '999px',
                        fontSize: '0.75rem',
                        background: '#e2e8f0',
                      }}>
                        {c.type}
                      </span>
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      {c.description}
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      {c.value} {c.unit}
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      <span style={{
                        padding: '0.2rem 0.6rem',
                        borderRadius: '999px',
                        fontSize: '0.75rem',
                        fontWeight: 'bold',
                        background: c.severity === 'high' ? '#fee2e2' : c.severity === 'medium' ? '#fef3c7' : '#dcfce7',
                        color: c.severity === 'high' ? '#991b1b' : c.severity === 'medium' ? '#92400e' : '#166534'
                      }}>
                        {c.severity.toUpperCase()}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}