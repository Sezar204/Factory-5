import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface ReportTemplate {
  id: string;
  name: string;
  category: string;
  description: string;
  fields: string[];
  defaultPeriod: string;
  isActive: boolean;
}

interface ScheduledReport {
  id: string;
  template_id: string;
  frequency: string;
  recipients: string[];
  format: string;
  isActive: boolean;
  createdAt: string;
}

export default function AdvancedReportsPage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [templates, setTemplates] = useState<ReportTemplate[]>([]);
  const [schedules, setSchedules] = useState<ScheduledReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  const [generating, setGenerating] = useState(false);
  const [reportData, setReportData] = useState<any>(null);
  const [showSchedule, setShowSchedule] = useState(false);

  useEffect(() => {
    Promise.all([
      fetch(`http://localhost:8001/api/v1/factories/${factoryId}/reports/advanced/templates`),
      fetch(`http://localhost:8001/api/v1/factories/${factoryId}/reports/advanced/schedules`),
    ])
      .then(async ([templatesRes, schedulesRes]) => {
        if (!templatesRes.ok || !schedulesRes.ok) throw new Error('Failed to fetch data');
        const templatesData = await templatesRes.json();
        const schedulesData = await schedulesRes.json();
        setTemplates(templatesData);
        setSchedules(schedulesData);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId]);

  const handleGenerateReport = async () => {
    if (!selectedTemplate) return;
    
    setGenerating(true);
    try {
      const response = await fetch(
        `http://localhost:8001/api/v1/factories/${factoryId}/reports/advanced/generate`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            templateId: selectedTemplate,
            period: 'weekly',
            filters: {},
          }),
        }
      );
      if (!response.ok) throw new Error('Failed to generate report');
      const data = await response.json();
      setReportData(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate report');
    } finally {
      setGenerating(false);
    }
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <h2>⏳ Loading reports...</h2>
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
        <h1 style={{ fontSize: '2rem', margin: 0 }}>📊 Advanced Reports</h1>
        <button
          style={{
            padding: '0.75rem 1.5rem',
            background: '#2563eb',
            color: 'white',
            border: 'none',
            borderRadius: '8px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => setShowSchedule(!showSchedule)}
        >
          {showSchedule ? '📋 View Templates' : '📅 Schedule Report'}
        </button>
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

      {showSchedule ? (
        <div style={{
          padding: '1.5rem',
          background: 'white',
          borderRadius: '12px',
          boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
          marginBottom: '2rem'
        }}>
          <h2 style={{ fontSize: '1.25rem', marginBottom: '1rem' }}>📅 Scheduled Reports</h2>
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
              <thead>
                <tr style={{ background: '#f1f5f9' }}>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Template</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Frequency</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Format</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Status</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {schedules.map((schedule) => {
                  const template = templates.find(t => t.id === schedule.template_id);
                  return (
                    <tr key={schedule.id}>
                      <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontWeight: 'bold' }}>
                        {template?.name || 'Unknown'}
                      </td>
                      <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{schedule.frequency}</td>
                      <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{schedule.format}</td>
                      <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                        <span style={{
                          padding: '0.2rem 0.6rem',
                          borderRadius: '999px',
                          fontSize: '0.75rem',
                          background: schedule.isActive ? '#dcfce7' : '#fee2e2',
                          color: schedule.isActive ? '#166534' : '#991b1b'
                        }}>
                          {schedule.isActive ? '✅ Active' : '⛔ Inactive'}
                        </span>
                      </td>
                      <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                        <button
                          style={{
                            padding: '0.2rem 0.6rem',
                            background: '#3b82f6',
                            color: 'white',
                            border: 'none',
                            borderRadius: '4px',
                            cursor: 'pointer',
                            fontSize: '0.75rem'
                          }}
                          onClick={() => alert('📋 Viewing schedule details...')}
                        >
                          View
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <>
          {/* Templates */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))',
            gap: '1.5rem',
            marginBottom: '2rem'
          }}>
            {templates.map((template) => (
              <div
                key={template.id}
                style={{
                  padding: '1.5rem',
                  background: selectedTemplate === template.id ? '#dbeafe' : 'white',
                  borderRadius: '12px',
                  boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
                  cursor: 'pointer',
                  border: selectedTemplate === template.id ? '2px solid #2563eb' : '1px solid #e2e8f0',
                  transition: 'box-shadow 0.2s'
                }}
                onClick={() => setSelectedTemplate(template.id)}
              >
                <h3 style={{ margin: 0, fontSize: '1rem' }}>{template.name}</h3>
                <span style={{
                  padding: '0.15rem 0.5rem',
                  borderRadius: '999px',
                  fontSize: '0.7rem',
                  background: '#dbeafe',
                  color: '#1e40af'
                }}>
                  {template.category}
                </span>
                <p style={{ color: '#64748b', fontSize: '0.875rem', margin: '0.5rem 0 0 0' }}>
                  {template.description}
                </p>
                <div style={{ marginTop: '0.5rem', display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                  {template.fields.map((field, idx) => (
                    <span key={idx} style={{
                      padding: '0.1rem 0.4rem',
                      borderRadius: '4px',
                      fontSize: '0.65rem',
                      background: '#f1f5f9'
                    }}>
                      {field}
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>

          {/* Generate Button */}
          <div style={{ display: 'flex', gap: '1rem', marginBottom: '2rem' }}>
            <button
              style={{
                padding: '0.75rem 2rem',
                background: selectedTemplate ? '#22c55e' : '#94a3b8',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: selectedTemplate ? 'pointer' : 'not-allowed',
                fontWeight: 'bold'
              }}
              onClick={handleGenerateReport}
              disabled={!selectedTemplate || generating}
            >
              {generating ? '⏳ Generating...' : '🚀 Generate Report'}
            </button>
          </div>

          {/* Report Result */}
          {reportData && (
            <div style={{
              padding: '1.5rem',
              background: 'white',
              borderRadius: '12px',
              boxShadow: '0 1px 3px rgba(0,0,0,0.1)'
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
                <h3 style={{ margin: 0 }}>📄 {reportData.name}</h3>
                <span style={{ fontSize: '0.875rem', color: '#64748b' }}>
                  Generated: {new Date(reportData.generatedAt).toLocaleString()}
                </span>
              </div>
              
              <div style={{
                display: 'grid',
                gridTemplateColumns: 'repeat(auto-fill, minmax(150px, 1fr))',
                gap: '1rem',
                marginBottom: '1rem'
              }}>
                <div style={{ padding: '1rem', background: '#f8fafc', borderRadius: '8px' }}>
                  <div style={{ color: '#64748b', fontSize: '0.75rem' }}>Total</div>
                  <div style={{ fontSize: '1.25rem', fontWeight: 'bold' }}>{reportData.summary.total}</div>
                </div>
                <div style={{ padding: '1rem', background: '#f8fafc', borderRadius: '8px' }}>
                  <div style={{ color: '#64748b', fontSize: '0.75rem' }}>Average</div>
                  <div style={{ fontSize: '1.25rem', fontWeight: 'bold' }}>{reportData.summary.average}</div>
                </div>
                <div style={{ padding: '1rem', background: '#f8fafc', borderRadius: '8px' }}>
                  <div style={{ color: '#64748b', fontSize: '0.75rem' }}>Max</div>
                  <div style={{ fontSize: '1.25rem', fontWeight: 'bold' }}>{reportData.summary.max}</div>
                </div>
                <div style={{ padding: '1rem', background: '#f8fafc', borderRadius: '8px' }}>
                  <div style={{ color: '#64748b', fontSize: '0.75rem' }}>Min</div>
                  <div style={{ fontSize: '1.25rem', fontWeight: 'bold' }}>{reportData.summary.min}</div>
                </div>
              </div>

              <div style={{ overflowX: 'auto' }}>
                <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
                  <thead>
                    <tr style={{ background: '#f1f5f9' }}>
                      <th style={{ padding: '0.5rem 0.75rem', textAlign: 'left' }}>Label</th>
                      <th style={{ padding: '0.5rem 0.75rem', textAlign: 'left' }}>Value</th>
                    </tr>
                  </thead>
                  <tbody>
                    {reportData.data.map((item: any, idx: number) => (
                      <tr key={idx}>
                        <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{item.label}</td>
                        <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{item.value}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <button
                style={{
                  marginTop: '1rem',
                  padding: '0.5rem 1.5rem',
                  background: '#3b82f6',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer'
                }}
                onClick={() => alert('📎 Report will be downloaded as PDF.')}
              >
                📥 Download PDF
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}