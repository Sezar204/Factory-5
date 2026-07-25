import { useState, useEffect, useCallback } from 'react';
import type { CSSProperties } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

const API = 'http://localhost:8001';

interface Product {
  id: string;
  sku: string;
  name: string;
  category: string;
  unit: string;
  unit_cost: number;
  unit_price: number;
  stock_quantity: number;
  reorder_level: number;
  stock_status: string;
  is_active: boolean;
}

interface Customer {
  id: string;
  code: string;
  name: string;
  city?: string;
  country?: string;
  email?: string;
  phone?: string;
  is_active: boolean;
}

interface Supplier {
  id: string;
  code: string;
  name: string;
  lead_time_days?: number;
  payment_terms?: string;
  orders_count: number;
  on_time_deliveries: number;
  late_deliveries: number;
  on_time_rate: number;
  is_active: boolean;
}

interface Machine {
  id: string;
  code: string;
  name: string;
  status: string;
  downtime_hours: number;
  maintenance_hours: number;
  total_lost_hours: number;
  is_active: boolean;
}

interface ProductionLine {
  id: string;
  code: string;
  name: string;
  target_units: number;
  actual_units: number;
  efficiency: number;
  status: string;
  is_active: boolean;
}

interface BomItem {
  material_product_id: string;
  material_name: string;
  quantity: number;
  unit: string;
}

interface Bom {
  id: string;
  bom_id: string;
  product_id: string;
  version: number;
  items: BomItem[];
  notes?: string;
  is_active: boolean;
}

type Tab = 'products' | 'customers' | 'suppliers' | 'machines' | 'lines' | 'bom';

const TABS: { key: Tab; label: string; question: string }[] = [
  { key: 'products', label: '📦 Products', question: 'What does this factory make and hold?' },
  { key: 'customers', label: '🤝 Customers', question: 'Who does this factory sell to?' },
  { key: 'suppliers', label: '🚚 Suppliers', question: 'Who supplies this factory and how reliably?' },
  { key: 'machines', label: '⚙️ Machines', question: 'What equipment does this factory run?' },
  { key: 'lines', label: '🏭 Production Lines', question: 'Which lines produce for this factory?' },
  { key: 'bom', label: '🧾 BOMs', question: 'What goes into each product?' },
];

function authHeaders(): HeadersInit {
  const token = localStorage.getItem('access_token');
  return token ? { Authorization: `Bearer ${token}` } : {};
}

const th: CSSProperties = {
  padding: '0.5rem 0.75rem',
  borderBottom: '2px solid #e2e8f0',
  textAlign: 'left',
  fontSize: '0.8rem',
  color: '#64748b',
};

const td: CSSProperties = {
  padding: '0.5rem 0.75rem',
  borderBottom: '1px solid #e2e8f0',
};

const input: CSSProperties = {
  padding: '0.4rem 0.6rem',
  border: '1px solid #cbd5e1',
  borderRadius: '6px',
  fontSize: '0.85rem',
};

export default function MasterDataPage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [tab, setTab] = useState<Tab>('products');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const [products, setProducts] = useState<Product[]>([]);
  const [customers, setCustomers] = useState<Customer[]>([]);
  const [suppliers, setSuppliers] = useState<Supplier[]>([]);
  const [machines, setMachines] = useState<Machine[]>([]);
  const [lines, setLines] = useState<ProductionLine[]>([]);
  const [boms, setBoms] = useState<Record<string, Bom>>({});

  const [form, setForm] = useState<Record<string, string>>({});

  const load = useCallback(() => {
    setLoading(true);
    const opts = { headers: authHeaders() };
    Promise.all([
      fetch(`${API}/api/v1/factories/${factoryId}/products`, opts).then(r => r.json()),
      fetch(`${API}/api/v1/factories/${factoryId}/customers`, opts).then(r => r.json()),
      fetch(`${API}/api/v1/factories/${factoryId}/suppliers`, opts).then(r => r.json()),
      fetch(`${API}/api/v1/factories/${factoryId}/machines`, opts).then(r => r.json()),
      fetch(`${API}/api/v1/factories/${factoryId}/production-lines`, opts).then(r => r.json()),
    ])
      .then(async ([p, c, s, m, l]) => {
        setProducts(Array.isArray(p) ? p : []);
        setCustomers(Array.isArray(c) ? c : []);
        setSuppliers(Array.isArray(s) ? s : []);
        setMachines(Array.isArray(m) ? m : []);
        setLines(Array.isArray(l) ? l : []);
        // Fetch active BOMs for all products that have one
        const bomMap: Record<string, Bom> = {};
        if (Array.isArray(p)) {
          await Promise.all(
            p.map((prod: Product) =>
              fetch(`${API}/api/v1/factories/${factoryId}/products/${prod.id}/bom`, opts)
                .then(r => (r.ok ? r.json() : null))
                .then(b => { if (b) bomMap[prod.id] = b; })
                .catch(() => null)
            )
          );
        }
        setBoms(bomMap);
        setError(null);
      })
      .catch(err => setError(err.message))
      .finally(() => setLoading(false));
  }, [factoryId]);

  useEffect(() => { load(); }, [load]);

  const create = (entity: string, body: Record<string, unknown>) => {
    fetch(`${API}/api/v1/factories/${factoryId}/${entity}`, {
      method: 'POST',
      headers: { ...authHeaders(), 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    })
      .then(async r => {
        if (!r.ok) throw new Error((await r.json()).detail || 'Create failed');
        setForm({});
        load();
      })
      .catch(err => window.alert(`❌ ${err.message}`));
  };

  const field = (key: string, placeholder: string, type = 'text') => (
    <input
      key={key}
      style={input}
      type={type}
      placeholder={placeholder}
      value={form[key] ?? ''}
      onChange={e => setForm({ ...form, [key]: e.target.value })}
    />
  );

  const createBar = (entity: string, fields: [string, string][], extra?: Record<string, unknown>) => (
    <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
      {fields.map(([key, ph]) => field(key, ph))}
      <button
        style={{ ...input, background: '#2563eb', color: 'white', border: 'none', cursor: 'pointer' }}
        onClick={() => {
          const body: Record<string, unknown> = { ...extra };
          fields.forEach(([key]) => {
            const v = form[key];
            if (v !== undefined && v !== '') {
              const n = Number(v);
              body[key] = v !== '' && !isNaN(n) && phIsNumber(key) ? n : v;
            }
          });
          create(entity, body);
        }}
      >
        ➕ Add
      </button>
    </div>
  );

  const phIsNumber = (key: string) =>
    ['unit_cost', 'unit_price', 'stock_quantity', 'reorder_level', 'lead_time_days',
      'downtime_hours', 'maintenance_hours', 'target_units', 'actual_units'].includes(key);

  const renderTable = () => {
    switch (tab) {
      case 'products':
        return (
          <>
            {createBar('products', [['sku', 'SKU*'], ['name', 'Name*'],
              ['stock_quantity', 'Stock'], ['reorder_level', 'Reorder Lvl'],
              ['unit_cost', 'Cost'], ['unit_price', 'Price']],
              { category: 'finished_good', unit: 'pcs' })}
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead><tr>
                <th style={th}>SKU</th><th style={th}>Name</th><th style={th}>Category</th>
                <th style={th}>Stock</th><th style={th}>Reorder</th><th style={th}>Price</th>
                <th style={th}>Status</th>
              </tr></thead>
              <tbody>
                {products.map(p => (
                  <tr key={p.id} style={{ opacity: p.is_active ? 1 : 0.45 }}>
                    <td style={td}>{p.sku}</td>
                    <td style={{ ...td, fontWeight: 'bold' }}>{p.name}</td>
                    <td style={td}>{p.category}</td>
                    <td style={td}>{p.stock_quantity} {p.unit}</td>
                    <td style={td}>{p.reorder_level}</td>
                    <td style={td}>${p.unit_price}</td>
                    <td style={td}>
                      <span style={{
                        padding: '0.15rem 0.5rem', borderRadius: '999px', fontSize: '0.75rem',
                        background: p.stock_status === 'In Stock' ? '#dcfce7' : p.stock_status === 'Low Stock' ? '#fef9c3' : '#fee2e2',
                      }}>{p.stock_status}</span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        );
      case 'customers':
        return (
          <>
            {createBar('customers', [['code', 'Code*'], ['name', 'Name*'], ['city', 'City'], ['country', 'Country'], ['email', 'Email']])}
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead><tr><th style={th}>Code</th><th style={th}>Name</th><th style={th}>City</th><th style={th}>Country</th><th style={th}>Email</th><th style={th}>Phone</th></tr></thead>
              <tbody>
                {customers.map(c => (
                  <tr key={c.id} style={{ opacity: c.is_active ? 1 : 0.45 }}>
                    <td style={td}>{c.code}</td><td style={{ ...td, fontWeight: 'bold' }}>{c.name}</td>
                    <td style={td}>{c.city}</td><td style={td}>{c.country}</td>
                    <td style={td}>{c.email}</td><td style={td}>{c.phone}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        );
      case 'suppliers':
        return (
          <>
            {createBar('suppliers', [['code', 'Code*'], ['name', 'Name*'], ['lead_time_days', 'Lead (days)'], ['payment_terms', 'Terms']])}
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead><tr><th style={th}>Code</th><th style={th}>Name</th><th style={th}>Lead Time</th><th style={th}>Terms</th><th style={th}>Orders</th><th style={th}>On-Time</th><th style={th}>Late</th><th style={th}>OT %</th></tr></thead>
              <tbody>
                {suppliers.map(s => (
                  <tr key={s.id} style={{ opacity: s.is_active ? 1 : 0.45 }}>
                    <td style={td}>{s.code}</td><td style={{ ...td, fontWeight: 'bold' }}>{s.name}</td>
                    <td style={td}>{s.lead_time_days}d</td><td style={td}>{s.payment_terms}</td>
                    <td style={td}>{s.orders_count}</td><td style={td}>{s.on_time_deliveries}</td>
                    <td style={td}>{s.late_deliveries}</td><td style={td}>{s.on_time_rate}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        );
      case 'machines':
        return (
          <>
            {createBar('machines', [['code', 'Code*'], ['name', 'Name*']], { status: 'idle' })}
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead><tr><th style={th}>Code</th><th style={th}>Name</th><th style={th}>Status</th><th style={th}>Downtime (h)</th><th style={th}>Maintenance (h)</th><th style={th}>Total Lost</th></tr></thead>
              <tbody>
                {machines.map(m => (
                  <tr key={m.id} style={{ opacity: m.is_active ? 1 : 0.45 }}>
                    <td style={td}>{m.code}</td><td style={{ ...td, fontWeight: 'bold' }}>{m.name}</td>
                    <td style={td}>{m.status}</td><td style={td}>{m.downtime_hours}</td>
                    <td style={td}>{m.maintenance_hours}</td><td style={td}>{m.total_lost_hours}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        );
      case 'lines':
        return (
          <>
            {createBar('production-lines', [['code', 'Code*'], ['name', 'Name*'], ['target_units', 'Target'], ['actual_units', 'Actual']])}
            <table style={{ width: '100%', borderCollapse: 'collapse' }}>
              <thead><tr><th style={th}>Code</th><th style={th}>Name</th><th style={th}>Target</th><th style={th}>Actual</th><th style={th}>Efficiency</th><th style={th}>Status</th></tr></thead>
              <tbody>
                {lines.map(l => (
                  <tr key={l.id} style={{ opacity: l.is_active ? 1 : 0.45 }}>
                    <td style={td}>{l.code}</td><td style={{ ...td, fontWeight: 'bold' }}>{l.name}</td>
                    <td style={td}>{l.target_units}</td><td style={td}>{l.actual_units}</td>
                    <td style={td}>{l.efficiency}%</td><td style={td}>{l.status}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </>
        );
      case 'bom': {
        const withBom = products.filter(p => boms[p.id]);
        if (withBom.length === 0) {
          return <div style={{ color: '#64748b' }}>No bills of materials defined yet.</div>;
        }
        return (
          <>
            {withBom.map(p => {
              const bom = boms[p.id];
              return (
                <div key={p.id} style={{ marginBottom: '1.5rem', padding: '1rem', background: '#f8fafc', borderRadius: '8px' }}>
                  <div style={{ fontWeight: 'bold', marginBottom: '0.5rem' }}>
                    {p.name} <span style={{ color: '#64748b', fontWeight: 'normal' }}>— BOM v{bom.version} (active)</span>
                  </div>
                  <table style={{ width: '100%', borderCollapse: 'collapse' }}>
                    <thead><tr><th style={th}>Material</th><th style={th}>Quantity</th><th style={th}>Unit</th></tr></thead>
                    <tbody>
                      {bom.items.map((item, i) => (
                        <tr key={i}><td style={td}>{item.material_name}</td><td style={td}>{item.quantity}</td><td style={td}>{item.unit}</td></tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              );
            })}
          </>
        );
      }
    }
  };

  return (
    <div style={{ padding: '2rem', maxWidth: '1200px', margin: '0 auto' }}>
      <button
        style={{ marginBottom: '1rem', background: 'none', border: 'none', color: '#2563eb', cursor: 'pointer' }}
        onClick={() => navigate(`/factory/${factoryId}`)}
      >
        ← Back to Workspace
      </button>
      <h2 style={{ marginBottom: '0.25rem' }}>🗃 Master Data</h2>
      <div style={{ color: '#64748b', marginBottom: '1rem', fontSize: '0.9rem' }}>
        {TABS.find(t => t.key === tab)?.question}
      </div>

      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
        {TABS.map(t => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            style={{
              padding: '0.4rem 0.9rem', borderRadius: '999px', cursor: 'pointer',
              border: tab === t.key ? '1px solid #2563eb' : '1px solid #e2e8f0',
              background: tab === t.key ? '#eff6ff' : 'white',
              fontWeight: tab === t.key ? 'bold' : 'normal',
            }}
          >
            {t.label}
          </button>
        ))}
      </div>

      <div style={{ background: 'white', padding: '1.5rem', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
        {loading ? '⏳ Loading...' : error ? `❌ ${error}` : renderTable()}
      </div>
    </div>
  );
}
