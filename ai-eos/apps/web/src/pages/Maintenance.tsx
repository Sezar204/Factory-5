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

interface MaintenanceData {
  id: number;
  machine: string;
  downtime: number;
  maintenance: number;
  total: number;
}

interface Task {
  id: string;
  machine: string;
  type: string;
  status: string;
  date: string;
}

export default function MaintenancePage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [maintenanceData, setMaintenanceData] = useState<MaintenanceData[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    Promise.all([
      fetch(`http://localhost:8001/api/v1/factories/${factoryId}/maintenance`),
      fetch(`http://localhost:8001/api/v1/factories/${factoryId}/maintenance/tasks`),
    ])
      .then(async ([maintenanceRes, tasksRes]) => {
        if (!maintenanceRes.ok || !tasksRes.ok) throw new Error('Failed to fetch maintenance data');
        const maintenanceData = await maintenanceRes.json();
        const tasksData = await tasksRes.json();
        setMaintenanceData(maintenanceData);
        setTasks(tasksData);
        setLoading(false);
      })
      .catch(err => {
        setError(err.message);
        setLoading(false);
      });
  }, [factoryId]);

  if (loading) return <div style={{ padding: '2rem', textAlign: 'center' }}>⏳ Loading maintenance...</div>;
  if (error) return <div style={{ padding: '2rem', textAlign: 'center', color: '#ef4444' }}>❌ Error: {error}</div>;

  const activeTasks = tasks.filter(t => t.status === 'In Progress' || t.status === 'Scheduled' || t.status === 'Pending').length;

  return (
    <div style={{ padding: '2rem', maxWidth: '1400px', margin: '0 auto' }}>
      <button
        style={{ background: 'none', border: 'none', color: '#2563eb', cursor: 'pointer', fontSize: '1rem', marginBottom: '1.5rem' }}
        onClick={() => navigate(`/factory/${factoryId}`)}
      >
        ← Back to Factory
      </button>

      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '2rem', margin: 0 }}>🔧 Maintenance</h1>
        <div style={{ display: 'flex', gap: '1rem' }}>
          <button
            style={{ padding: '0.75rem 1.5rem', background: '#2563eb', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}
            onClick={() => navigate(`/factory/${factoryId}/import`)}
          >
            + New Task
          </button>
          <button
            style={{ padding: '0.75rem 1.5rem', background: '#22c55e', color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontWeight: 'bold' }}
            onClick={() => alert('📊 Maintenance Report\n\nActive Tasks: ' + activeTasks + '\nMTBF: 48 hrs\nMTTR: 2.5 hrs\nAvailability: 92%')}
          >
            📊 Report
          </button>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '1rem', marginBottom: '2rem' }}>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Active Tasks</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold', color: '#eab308' }}>{activeTasks}</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>MTBF</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>48 hrs</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>MTTR</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>2.5 hrs</div>
        </div>
        <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
          <div style={{ color: '#64748b', fontSize: '0.875rem' }}>Availability</div>
          <div style={{ fontSize: '1.75rem', fontWeight: 'bold' }}>92%</div>
        </div>
      </div>

      <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', marginBottom: '2rem' }}>
        <h3>Machine Downtime & Maintenance</h3>
        <ResponsiveContainer width="100%" height={300}>
          <BarChart data={maintenanceData}>
            <CartesianGrid strokeDasharray="3 3" />
            <XAxis dataKey="machine" />
            <YAxis />
            <Tooltip />
            <Legend />
            <Bar dataKey="downtime" fill="#ef4444" name="Downtime (hrs)" />
            <Bar dataKey="maintenance" fill="#3b82f6" name="Maintenance (hrs)" />
          </BarChart>
        </ResponsiveContainer>
      </div>

      <div style={{ padding: '1.5rem', background: 'white', borderRadius: '12px', boxShadow: '0 1px 3px rgba(0,0,0,0.1)' }}>
        <h3>📋 Maintenance Tasks</h3>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#f1f5f9' }}>
                <th>Task ID</th><th>Machine</th><th>Type</th><th>Status</th><th>Date</th><th>Actions</th>
              </tr>
            </thead>
            <tbody>
              {tasks.map((task) => (
                <tr key={task.id}>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontWeight: 'bold' }}>{task.id}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{task.machine}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem', borderRadius: '999px', fontSize: '0.75rem',
                      background: task.type === 'Emergency' ? '#fee2e2' : '#dbeafe',
                      color: task.type === 'Emergency' ? '#991b1b' : '#1e40af'
                    }}>
                      {task.type}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem', borderRadius: '999px', fontSize: '0.75rem',
                      background: task.status === 'Completed' ? '#dcfce7' : '#fef3c7',
                      color: task.status === 'Completed' ? '#166534' : '#92400e'
                    }}>
                      {task.status}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>{task.date}</td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    {task.status === 'Pending' && (
                      <button
                        style={{ padding: '0.2rem 0.6rem', background: '#22c55e', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem', marginRight: '0.3rem' }}
                        onClick={() => alert('▶️ Starting ' + task.id + '...')}
                      >
                        Start
                      </button>
                    )}
                    {task.status === 'In Progress' && (
                      <button
                        style={{ padding: '0.2rem 0.6rem', background: '#8b5cf6', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem', marginRight: '0.3rem' }}
                        onClick={() => alert('✅ Completing ' + task.id + '...')}
                      >
                        Complete
                      </button>
                    )}
                    <button
                      style={{ padding: '0.2rem 0.6rem', background: '#3b82f6', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '0.75rem' }}
                      onClick={() => alert('📋 Viewing ' + task.id + ' details...')}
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