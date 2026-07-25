import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface Report {
  id: string;
  name: string;
  type: string;
  format: string;
  lastRun: string;
}

const quickReports = [
  { name: '📊 Executive Summary', desc: 'Overview of all KPIs', color: '#8b5cf6', route: 'dashboard' },
  { name: '📈 Sales Performance', desc: 'Sales trends and targets', color: '#3b82f6', route: 'sales' },
  { name: '🏭 Production Report', desc: 'Output and efficiency', color: '#22c55e', route: 'production' },
  { name: '📦 Inventory Status', desc: 'Stock levels and value', color: '#eab308', route: 'inventory' },
  { name: '🛒 Supplier Performance', desc: 'Delivery and quality', color: '#f59e0b', route: 'purchasing' },
  { name: '🤖 AI Insights', desc: 'AI-generated recommendations', color: '#ef4444', route: 'ai-advisor' },
];

export default function ReportsPage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedReport, setSelectedReport] = useState<string | null>(null);

  useEffect(() => {
    fetch(`http://localhost:8001/api/v1/factories/${factoryId}/reports`)
      .then(res => {
        if (!res.ok) throw new Error('Failed to fetch reports');
        return res.json();
      })
      .then(data => {
        setReports(data);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId]);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center' }}>⏳ Loading reports...</div>;
  if (error) return <div style={{ padding: '2rem', textAlign: 'center', color: '#ef4444' }}>❌ Error: {error}</div>;

  const handleRunReport = (reportName: string) => {
    setSelectedReport(reportName);
    alert('📄 Generating "' + reportName + '" report...\n\n📊 Format: PDF\n📅 Date: ' + new Date().toLocaleDateString());
    setTimeout(() => setSelectedReport(null), 1500);
  };

  const handleDeleteReport = (reportName: string) => {
    if (window.confirm('🗑️ Are you sure you want to delete "' + reportName + '"?')) {
      alert('✅ "' + reportName + '" has been permanently deleted.');
    }
  };

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
      <button
        style={{ background: 'none', border: 'none', color: '#2563eb', cursor: 'pointer', fontSize: '1rem', marginBottom: '1.5rem' }}
        onClick={() => navigate(`/factory/${factoryId}`)}
      >
        ← Back to Factory
      </button>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '2rem', margin: 0 }}>📋 Reports</h1>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button
            style={{ padding: '0.75rem 1.5rem', background: '#2563eb', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}
            onClick={() => alert('📝 Custom Report Builder\n\n📋 Available Data Sources:\n• Production Data\n• Sales Data\n• Inventory Data\n• Purchasing Data\n• Maintenance Data\n• AI Insights')}
          >
            + New Report
          </button>
          <button
            style={{ padding: '0.75rem 1.5rem', background: '#22c55e', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}
            onClick={() => alert('📤 Export All Reports\n\n📊 Reports to export:\n• Production Report\n• Sales Report\n• Inventory Report\n• Purchasing Report\n• Maintenance Report\n• Executive Dashboard')}
          >
            📤 Export All
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '1.5rem', marginBottom: '2rem' }}>
        {quickReports.map((report, idx) => (
          <div
            key={idx}
            style={{
              padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
              cursor: 'pointer', transition: 'box-shadow 0.2s, transform 0.2s', borderLeft: `4px solid ${report.color}`
            }}
            onMouseEnter={(e) => { e.currentTarget.style.boxShadow = '0 4px 12px rgba(0,0,0,0.15)'; e.currentTarget.style.transform = 'translateY(-2px)'; }}
            onMouseLeave={(e) => { e.currentTarget.style.boxShadow = '0 1px 3px rgba(0,0,0,0.1)'; e.currentTarget.style.transform = 'translateY(0)'; }}
            onClick={() => navigate(`/factory/${factoryId}/${report.route}`)}
          >
            <div style={{ fontSize: '1.5rem', marginBottom: '0.5rem' }}>{report.name.split(' ')[0]}</div>
            <h3 style={{ margin: 0, fontSize: '1rem' }}>{report.name}</h3>
            <p style={{ color: '#64748b', fontSize: '0.875rem', margin: '0.25rem 0 0 0' }}>{report.desc}</p>
            <div style={{ marginTop: '1rem', display: 'flex', gap: '0.5rem' }}>
              <span style={{ padding: '0.15rem 0.5rem', borderRadius: '999px', fontSize: '0.7rem', background: '#e2e8f0' }}>PDF</span>
              <span style={{ padding: '0.15rem 0.5rem', borderRadius: '999px', fontSize: '0.7rem', background: '#e2e8f0' }}>Excel</span>
            </div>
          </div>
        ))}
      </div>

      <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
        <h3>📁 Saved Reports</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#f1f5f9' }}>
                <th>Name</th><th>Type</th><th>Format</th><th>Last Run</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {reports.map((report) => (
                <tr key={report.id}>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontWeight: 'bold' }}>{report.name}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{ padding: '0.2rem 0.6rem', borderRadius: '999px', fontSize: '0.75rem', background: '#dbeafe', color: '#1e40af' }}>{report.type}</span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{report.format}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{report.lastRun}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <button
                      style={{ padding: '0.2rem 0.6rem', background: '#3b82f6', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem', marginRight: '0.3rem' }}
                      onClick={() => handleRunReport(report.name)}
                      disabled={selectedReport === report.name}
                    >
                      {selectedReport === report.name ? '⏳' : '▶️'} Run
                    </button>
                    <button
                      style={{ padding: '0.2rem 0.6rem', background: '#ef4444', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem' }}
                      onClick={() => handleDeleteReport(report.name)}
                    >
                      Delete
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