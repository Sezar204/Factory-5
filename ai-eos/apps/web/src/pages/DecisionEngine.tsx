import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface Evidence {
  id: string;
  type: string;
  reference_id: string;
  description: string;
  confidence: number;
}

interface Explanation {
  why: string;
  evidence: string[];
  applied_rules: string[];
  applied_policies: string[];
  confidence: number;
  alternatives_considered: string[];
  assumptions: string[];
}

interface Decision {
  id: string;
  factory_id: string;
  title: string;
  description: string;
  priority: 'p1' | 'p2' | 'p3' | 'p4';
  status: 'detected' | 'analyzed' | 'generated' | 'reviewed' | 'approved' | 'rejected' | 'executing' | 'completed' | 'evaluated' | 'closed';
  source: 'ai' | 'rule' | 'user' | 'imported' | 'external' | 'emergency';
  confidence_score: number;
  expected_impact: Record<string, any>;
  actual_impact?: Record<string, any>;
  explanation?: Explanation;
  task_ids: string[];
  created_at: string;
  updated_at: string;
}

interface Recommendation {
  id: string;
  factory_id: string;
  title: string;
  description: string;
  confidence: number;
  reasoning: string;
  explanation: Explanation;
  status: 'generated' | 'reviewed' | 'accepted' | 'rejected' | 'expired' | 'superseded';
  created_at: string;
  decision_id?: string;
}

interface Task {
  id: string;
  factory_id: string;
  title: string;
  description: string;
  priority: 'p1' | 'p2' | 'p3' | 'p4';
  status: 'created' | 'assigned' | 'in_progress' | 'completed' | 'verified';
  decision_id?: string;
  due_date?: string;
  created_at: string;
}

const PRIORITY_LABELS: Record<string, string> = {
  p1: '🔴 Critical',
  p2: '🟠 High',
  p3: '🟡 Medium',
  p4: '🟢 Low',
};

const STATUS_LABELS: Record<string, string> = {
  detected: '📡 Detected',
  analyzed: '🔍 Analyzed',
  generated: '📄 Generated',
  reviewed: '👀 Reviewed',
  approved: '✅ Approved',
  rejected: '❌ Rejected',
  executing: '⚡ Executing',
  completed: '✔️ Completed',
  evaluated: '📊 Evaluated',
  closed: '🔒 Closed',
};

const TASK_STATUS_LABELS: Record<string, string> = {
  created: '📝 Created',
  assigned: '👤 Assigned',
  in_progress: '🔄 In Progress',
  completed: '✅ Completed',
  verified: '✔️ Verified',
};

const REC_STATUS_LABELS: Record<string, string> = {
  generated: '📄 Generated',
  reviewed: '👀 Reviewed',
  accepted: '✅ Accepted',
  rejected: '❌ Rejected',
  expired: '⏰ Expired',
  superseded: '🔄 Superseded',
};

export default function DecisionEnginePage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [decisions, setDecisions] = useState<Decision[]>([]);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'decisions' | 'recommendations' | 'tasks'>('decisions');

  const fetchData = async () => {
    try {
      const [decisionsRes, recsRes, tasksRes] = await Promise.all([
        fetch(`http://localhost:8001/api/v1/factories/${factoryId}/decisions`),
        fetch(`http://localhost:8001/api/v1/factories/${factoryId}/recommendations`),
        fetch(`http://localhost:8001/api/v1/factories/${factoryId}/tasks`),
      ]);

      if (decisionsRes.ok) setDecisions(await decisionsRes.json());
      if (recsRes.ok) setRecommendations(await recsRes.json());
      if (tasksRes.ok) setTasks(await tasksRes.json());
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [factoryId]);

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'p1': return '#ef4444';
      case 'p2': return '#f59e0b';
      case 'p3': return '#eab308';
      case 'p4': return '#22c55e';
      default: return '#64748b';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'approved': return '#22c55e';
      case 'rejected': return '#ef4444';
      case 'closed': return '#64748b';
      default: return '#3b82f6';
    }
  };

  const formatDate = (dateStr?: string) => {
    if (!dateStr) return 'N/A';
    return new Date(dateStr).toLocaleDateString();
  };

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <h2>⏳ Loading Decision Engine...</h2>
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
          <h1 style={{ fontSize: '2rem', margin: 0 }}>🧠 Decision Engine</h1>
          <p style={{ color: '#64748b' }}>
            {decisions.length} decisions · {recommendations.length} recommendations · {tasks.length} tasks
          </p>
        </div>
        <div style={{ display: 'flex', gap: '1rem' }}>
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
            onClick={() => alert('Generate recommendation from AI...')}
          >
            🤖 Generate AI Recommendation
          </button>
        </div>
      </div>

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '2rem', borderBottom: '2px solid #e2e8f0', paddingBottom: '0.5rem' }}>
        <button
          style={{
            padding: '0.5rem 1.5rem',
            background: activeTab === 'decisions' ? '#2563eb' : 'transparent',
            color: activeTab === 'decisions' ? 'white' : '#0f172a',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => setActiveTab('decisions')}
        >
          📋 Decisions ({decisions.length})
        </button>
        <button
          style={{
            padding: '0.5rem 1.5rem',
            background: activeTab === 'recommendations' ? '#2563eb' : 'transparent',
            color: activeTab === 'recommendations' ? 'white' : '#0f172a',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => setActiveTab('recommendations')}
        >
          💡 Recommendations ({recommendations.length})
        </button>
        <button
          style={{
            padding: '0.5rem 1.5rem',
            background: activeTab === 'tasks' ? '#2563eb' : 'transparent',
            color: activeTab === 'tasks' ? 'white' : '#0f172a',
            border: 'none',
            borderRadius: '6px',
            cursor: 'pointer',
            fontWeight: 'bold'
          }}
          onClick={() => setActiveTab('tasks')}
        >
          📌 Tasks ({tasks.length})
        </button>
      </div>

      {/* Error */}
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

      {/* Decisions Tab */}
      {activeTab === 'decisions' && (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#f1f5f9' }}>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Title / Source</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Priority</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Status</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Confidence</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Created</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {decisions.map(decision => (
                <tr key={decision.id}>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <div style={{ fontWeight: 'bold' }}>{decision.title}</div>
                    <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{decision.description}</div>
                    <div style={{ fontSize: '0.7rem', color: '#94a3b8' }}>
                      Source: {decision.source} · {decision.task_ids.length} tasks
                    </div>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem',
                      borderRadius: '999px',
                      fontSize: '0.75rem',
                      fontWeight: 'bold',
                      background: getPriorityColor(decision.priority),
                      color: 'white'
                    }}>
                      {PRIORITY_LABELS[decision.priority] || decision.priority}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem',
                      borderRadius: '999px',
                      fontSize: '0.75rem',
                      background: getStatusColor(decision.status),
                      color: 'white'
                    }}>
                      {STATUS_LABELS[decision.status] || decision.status}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', textAlign: 'center' }}>
                    {decision.confidence_score}%
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontSize: '0.8rem' }}>
                    {formatDate(decision.created_at)}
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
                      onClick={() => alert(`View decision: ${decision.id}`)}
                    >
                      View
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Recommendations Tab */}
      {activeTab === 'recommendations' && (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#f1f5f9' }}>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Title / Reasoning</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Confidence</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Status</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Created</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {recommendations.map(rec => (
                <tr key={rec.id}>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <div style={{ fontWeight: 'bold' }}>{rec.title}</div>
                    <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{rec.description}</div>
                    <div style={{ fontSize: '0.7rem', color: '#94a3b8' }}>{rec.reasoning}</div>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', textAlign: 'center' }}>
                    {rec.confidence}%
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem',
                      borderRadius: '999px',
                      fontSize: '0.75rem',
                      background: rec.status === 'accepted' ? '#dcfce7' : rec.status === 'rejected' ? '#fee2e2' : '#f1f5f9',
                      color: rec.status === 'accepted' ? '#166534' : rec.status === 'rejected' ? '#991b1b' : '#0f172a'
                    }}>
                      {REC_STATUS_LABELS[rec.status] || rec.status}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontSize: '0.8rem' }}>
                    {formatDate(rec.created_at)}
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    {rec.status === 'generated' && (
                      <>
                        <button
                          style={{
                            padding: '0.2rem 0.6rem',
                            background: '#22c55e',
                            color: 'white',
                            border: 'none',
                            borderRadius: '4px',
                            cursor: 'pointer',
                            fontSize: '0.75rem',
                            marginRight: '0.3rem'
                          }}
                          onClick={() => alert(`Accept recommendation: ${rec.id}`)}
                        >
                          Accept
                        </button>
                        <button
                          style={{
                            padding: '0.2rem 0.6rem',
                            background: '#ef4444',
                            color: 'white',
                            border: 'none',
                            borderRadius: '4px',
                            cursor: 'pointer',
                            fontSize: '0.75rem'
                          }}
                          onClick={() => alert(`Reject recommendation: ${rec.id}`)}
                        >
                          Reject
                        </button>
                      </>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {/* Tasks Tab */}
      {activeTab === 'tasks' && (
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#f1f5f9' }}>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Title / Priority</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Status</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Due Date</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {tasks.map(task => (
                <tr key={task.id}>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <div style={{ fontWeight: 'bold' }}>{task.title}</div>
                    <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{task.description}</div>
                    <div style={{ marginTop: '0.25rem' }}>
                      <span style={{
                        padding: '0.15rem 0.5rem',
                        borderRadius: '999px',
                        fontSize: '0.7rem',
                        fontWeight: 'bold',
                        background: getPriorityColor(task.priority),
                        color: 'white'
                      }}>
                        {PRIORITY_LABELS[task.priority] || task.priority}
                      </span>
                    </div>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem',
                      borderRadius: '999px',
                      fontSize: '0.75rem',
                      background: task.status === 'verified' ? '#dcfce7' : task.status === 'completed' ? '#dbeafe' : '#f1f5f9',
                      color: task.status === 'verified' ? '#166534' : task.status === 'completed' ? '#1e40af' : '#0f172a'
                    }}>
                      {TASK_STATUS_LABELS[task.status] || task.status}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontSize: '0.8rem' }}>
                    {task.due_date ? formatDate(task.due_date) : 'No due date'}
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    {task.status === 'created' && (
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
                        onClick={() => alert(`Start task: ${task.id}`)}
                      >
                        Start
                      </button>
                    )}
                    {task.status === 'in_progress' && (
                      <button
                        style={{
                          padding: '0.2rem 0.6rem',
                          background: '#22c55e',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer',
                          fontSize: '0.75rem'
                        }}
                        onClick={() => alert(`Complete task: ${task.id}`)}
                      >
                        Complete
                      </button>
                    )}
                    {task.status === 'completed' && (
                      <button
                        style={{
                          padding: '0.2rem 0.6rem',
                          background: '#8b5cf6',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer',
                          fontSize: '0.75rem'
                        }}
                        onClick={() => alert(`Verify task: ${task.id}`)}
                      >
                        Verify
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}