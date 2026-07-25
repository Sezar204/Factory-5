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
} from 'recharts';

interface Supplier {
  id: number;
  supplier: string;
  orders: number;
  onTime: number;
  late: number;
}

interface PurchaseOrder {
  id: string;
  supplier: string;
  material: string;
  quantity: number;
  status: string;
  date: string;
}

export default function PurchasingPage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [orders, setOrders] = useState<PurchaseOrder[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      fetch(`http://localhost:8001/api/v1/factories/${factoryId}/purchasing/suppliers`),
      fetch(`http://localhost:8001/api/v1/factories/${factoryId}/purchasing/orders`),
    ])
      .then(async ([suppliersRes, ordersRes]) => {
        if (!suppliersRes.ok || !ordersRes.ok) throw new Error('Failed to fetch purchasing data');
        const suppliersData = await suppliersRes.json();
        const ordersData = await ordersRes.json();
        setSuppliers(suppliersData);
        setOrders(ordersData);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId]);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center' }}>⏳ Loading purchasing...</div>;
  if (error) return <div style={{ padding: '2rem', textAlign: 'center', color: '#ef4444' }}>❌ Error: {error}</div>;

  const totalSpend = orders.reduce((sum, p) => sum + p.quantity * 10, 0);
  const openOrders = orders.filter(p => p.status === 'Pending' || p.status === 'In Transit').length;

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
      <button
        style={{ background: 'none', border: 'none', color: '#2563eb', cursor: 'pointer', fontSize: '1rem', marginBottom: '1.5rem' }}
        onClick={() => navigate(`/factory/${factoryId}`)}
      >
        ← Back to Factory
      </button>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '2rem', margin: 0 }}>🛒 Purchasing</h1>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button
            style={{ padding: '0.75rem 1.5rem', background: '#2563eb', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}
            onClick={() => navigate(`/factory/${factoryId}/import`)}
          >
            + New PO
          </button>
          <button
            style={{ padding: '0.75rem 1.5rem', background: '#22c55e', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}
            onClick={() => alert('📤 Purchasing Report\n\nTotal Spend: $' + totalSpend + '\nOpen Orders: ' + openOrders)}
          >
            📤 Export
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '1rem', marginBottom: '2rem' }}>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Total Orders</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>{orders.length}</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Open Orders</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold', color: '#eab308' }}>{openOrders}</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Total Spend</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>${totalSpend.toLocaleString()}</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Avg Lead Time</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>3.5 days</div>
        </div>
      </div>

      <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', marginBottom: '2rem' }}>
        <h3>Supplier Performance</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={suppliers}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="supplier" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="orders" fill="#3b82f6" name="Total Orders" />
            <Bar dataKey="onTime" fill="#22c55e" name="On-Time" />
            <Bar dataKey="late" fill="#ef4444" name="Late" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
        <h3>📋 Purchase Orders</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#f1f5f9' }}>
                <th>PO #</th><th>Supplier</th><th>Material</th><th>Qty</th><th>Status</th><th>Date</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((po) => (
                <tr key={po.id}>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontWeight: 'bold' }}>{po.id}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{po.supplier}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{po.material}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{po.quantity}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem', borderRadius: '999px', fontSize: '0.75rem',
                      background: po.status === 'Received' ? '#dcfce7' : '#fef3c7',
                      color: po.status === 'Received' ? '#166534' : '#92400e'
                    }}>
                      {po.status}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{po.date}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    {po.status === 'Pending' && (
                      <button
                        style={{ padding: '0.2rem 0.6rem', background: '#22c55e', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem', marginRight: '0.3rem' }}
                        onClick={() => alert('✅ Receiving ' + po.id + '...')}
                      >
                        Receive
                      </button>
                    )}
                    <button
                      style={{ padding: '0.2rem 0.6rem', background: '#3b82f6', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem' }}
                      onClick={() => alert('📋 Viewing ' + po.id + ' details...')}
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