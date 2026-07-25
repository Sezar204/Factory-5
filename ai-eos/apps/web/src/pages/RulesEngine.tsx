import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface RuleCondition {
  field: string;
  operator: string;
  value: any;
  unit?: string;
}

interface RuleAction {
  type: string;
  parameters: Record<string, any>;
}

interface Rule {
  id: string;
  factory_id: string;
  name: string;
  description: string;
  type: 'alert' | 'trigger' | 'validation';
  severity: 'low' | 'medium' | 'high' | 'critical';
  status: 'draft' | 'active' | 'suspended' | 'retired';
  conditions: RuleCondition[];
  actions: RuleAction[];
  is_active: boolean;
  priority: number;
  trigger_count: number;
  last_triggered_at?: string;
  created_at: string;
}

interface Alert {
  id: string;
  factory_id: string;
  rule_id: string;
  title: string;
  description: string;
  severity: 'low' | 'medium' | 'high' | 'critical';
  status: 'active' | 'acknowledged' | 'resolved';
  triggered_at: string;
  acknowledged_at?: string;
  resolved_at?: string;
  resolution_notes?: string;
}

const RULE_TEMPLATES = [
  {
    name: '🔴 Low Inventory Alert',
    description: 'Alert when inventory drops below safety stock level',
    type: 'alert' as const,
    severity: 'high' as const,
    conditions: [{ field: 'inventory_level', operator: '<', value: 1000, unit: 'units' }],
    actions: [{ type: 'create_task', parameters: { description: 'Reorder inventory', priority: 'high' } }],
  },
  {
    name: '🟡 Quality Score Warning',
    description: 'Alert when quality score drops below threshold',
    type: 'alert' as const,
    severity: 'medium' as const,
    conditions: [{ field: 'quality_score', operator: '<', value: 90, unit: '%' }],
    actions: [{ type: 'send_notification', parameters: { channel: 'email', message: 'Quality check needed' } }],
  },
  {
    name: '🔵 Production Delay Detection',
    description: 'Alert when production output falls below target',
    type: 'alert' as const,
    severity: 'medium' as const,
    conditions: [{ field: 'production_output', operator: '<', value: 80, unit: '%' }],
    actions: [{ type: 'create_task', parameters: { description: 'Investigate production delay', priority: 'medium' } }],
  },
  {
    name: '🟢 Machine Maintenance Required',
    description: 'Alert when machine uptime falls below threshold',
    type: 'alert' as const,
    severity: 'high' as const,
    conditions: [{ field: 'machine_uptime', operator: '<', value: 85, unit: '%' }],
    actions: [{ type: 'create_task', parameters: { description: 'Schedule machine maintenance', priority: 'high' } }],
  },
  {
    name: '📦 Reorder Trigger',
    description: 'Trigger reorder when inventory is low and demand is high',
    type: 'trigger' as const,
    severity: 'medium' as const,
    conditions: [
      { field: 'inventory_level', operator: '<', value: 1500, unit: 'units' },
      { field: 'demand', operator: '>', value: 3000, unit: 'units' },
    ],
    actions: [{ type: 'create_task', parameters: { description: 'Create purchase order', priority: 'high' } }],
  },
  {
    name: '✅ Validation: Order Quantity',
    description: 'Validate that order quantity is within acceptable range',
    type: 'validation' as const,
    severity: 'low' as const,
    conditions: [{ field: 'order_quantity', operator: '>', value: 10000, unit: 'units' }],
    actions: [{ type: 'send_notification', parameters: { channel: 'email', message: 'Large order detected' } }],
  },
];

const SEVERITY_OPTIONS = ['low', 'medium', 'high', 'critical'];
const TYPE_OPTIONS = ['alert', 'trigger', 'validation'];
const OPERATOR_OPTIONS = ['>', '<', '>=', '<=', '==', '!=', 'contains', 'starts_with', 'ends_with'];
const FIELD_OPTIONS = ['inventory_level', 'quality_score', 'production_output', 'machine_uptime', 'demand', 'order_quantity', 'supplier_lead_time'];

export default function RulesEnginePage() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [rules, setRules] = useState<Rule[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showNewRule, setShowNewRule] = useState(false);
  const [selectedTemplate, setSelectedTemplate] = useState<number | null>(null);
  const [executing, setExecuting] = useState(false);
  const [executionResult, setExecutionResult] = useState<any>(null);
  const [filterStatus, setFilterStatus] = useState<string>('all');

  const [newRule, setNewRule] = useState<Partial<Rule>>({
    name: '',
    description: '',
    type: 'alert',
    severity: 'medium',
    status: 'draft',
    conditions: [{ field: 'inventory_level', operator: '>', value: '' }],
    actions: [{ type: 'create_task', parameters: {} }],
    is_active: true,
    priority: 1,
  });

  const fetchData = async () => {
    try {
      const [rulesRes, alertsRes] = await Promise.all([
        fetch(`http://localhost:8001/api/v1/factories/${factoryId}/rules/all`),
        fetch(`http://localhost:8001/api/v1/factories/${factoryId}/alerts`),
      ]);

      if (!rulesRes.ok) {
        let errorMsg = 'Failed to fetch rules';
        try {
          const data = await rulesRes.json();
          errorMsg = data.detail || data.message || errorMsg;
        } catch (e) {
          errorMsg = await rulesRes.text() || errorMsg;
        }
        throw new Error(errorMsg);
      }

      if (!alertsRes.ok) {
        let errorMsg = 'Failed to fetch alerts';
        try {
          const data = await alertsRes.json();
          errorMsg = data.detail || data.message || errorMsg;
        } catch (e) {
          errorMsg = await alertsRes.text() || errorMsg;
        }
        throw new Error(errorMsg);
      }

      const rulesData = await rulesRes.json();
      const alertsData = await alertsRes.json();
      
      setRules(rulesData);
      setAlerts(alertsData);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to fetch data');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, [factoryId]);

  const applyTemplate = (index: number) => {
    const template = RULE_TEMPLATES[index];
    setNewRule({
      name: template.name,
      description: template.description,
      type: template.type,
      severity: template.severity,
      status: 'draft',
      conditions: template.conditions.map(c => ({ ...c })),
      actions: template.actions.map(a => ({ ...a, parameters: { ...a.parameters } })),
      is_active: true,
      priority: 1,
    });
    setSelectedTemplate(index);
  };

  const addCondition = () => {
    setNewRule({
      ...newRule,
      conditions: [...(newRule.conditions || []), { field: 'inventory_level', operator: '>', value: '' }],
    });
  };

  const addAction = () => {
    setNewRule({
      ...newRule,
      actions: [...(newRule.actions || []), { type: 'create_task', parameters: {} }],
    });
  };

  const updateCondition = (index: number, field: string, value: any) => {
    const newConds = [...(newRule.conditions || [])];
    newConds[index] = { ...newConds[index], [field]: value };
    setNewRule({ ...newRule, conditions: newConds });
  };

  const removeCondition = (index: number) => {
    const newConds = [...(newRule.conditions || [])];
    newConds.splice(index, 1);
    setNewRule({ ...newRule, conditions: newConds });
  };

  const updateAction = (index: number, field: string, value: any) => {
    const newActions = [...(newRule.actions || [])];
    newActions[index] = { ...newActions[index], [field]: value };
    setNewRule({ ...newRule, actions: newActions });
  };

  const removeAction = (index: number) => {
    const newActions = [...(newRule.actions || [])];
    newActions.splice(index, 1);
    setNewRule({ ...newRule, actions: newActions });
  };

  const handleCreateRule = async () => {
  if (!newRule.name || !newRule.description) {
    setError('Please fill in name and description');
    return;
  }

  if (!newRule.conditions || newRule.conditions.length === 0) {
    setError('Please add at least one condition');
    return;
  }

  if (!newRule.actions || newRule.actions.length === 0) {
    setError('Please add at least one action');
    return;
  }

  try {
    const response = await fetch(`http://localhost:8001/api/v1/factories/${factoryId}/rules`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        ...newRule,
        factory_id: factoryId,  // ✅ إضافة factory_id إلى الجسم
      }),
    });

    let errorDetail = '';
    try {
      const data = await response.json();
      if (data.detail) {
        errorDetail = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
      } else if (data.message) {
        errorDetail = data.message;
      }
    } catch (e) {
      try {
        errorDetail = await response.text();
      } catch (e2) {
        errorDetail = `Status: ${response.status}`;
      }
    }

    if (!response.ok) {
      throw new Error(errorDetail || `Failed to create rule (${response.status})`);
    }

    setShowNewRule(false);
    setNewRule({
      name: '',
      description: '',
      type: 'alert',
      severity: 'medium',
      status: 'draft',
      conditions: [{ field: 'inventory_level', operator: '>', value: '' }],
      actions: [{ type: 'create_task', parameters: {} }],
      is_active: true,
      priority: 1,
    });
    setSelectedTemplate(null);
    await fetchData();
    setError(null);
  } catch (err) {
    setError(err instanceof Error ? err.message : 'Failed to create rule');
  }
};

  const handleExecuteRules = async () => {
    setExecuting(true);
    try {
      const context = {
        inventory_level: 1200,
        demand: 5000,
        production_output: 75,
        quality_score: 88,
        machine_uptime: 82,
        order_quantity: 15000,
        supplier_lead_time: 5,
      };

      const response = await fetch(`http://localhost:8001/api/v1/factories/${factoryId}/rules/execute`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(context),
      });

      if (!response.ok) {
        let errorMsg = 'Failed to execute rules';
        try {
          const data = await response.json();
          errorMsg = data.detail || data.message || errorMsg;
        } catch (e) {
          errorMsg = await response.text() || errorMsg;
        }
        throw new Error(errorMsg);
      }

      const result = await response.json();
      setExecutionResult(result);
      await fetchData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to execute rules');
    } finally {
      setExecuting(false);
    }
  };

  const toggleRuleStatus = async (ruleId: string, currentStatus: boolean) => {
    try {
      const rule = rules.find(r => r.id === ruleId);
      if (!rule) return;

      const updatedRule = { ...rule, is_active: !currentStatus };
      const response = await fetch(`http://localhost:8001/api/v1/factories/${factoryId}/rules/${ruleId}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(updatedRule),
      });

      if (!response.ok) {
        let errorMsg = 'Failed to update rule';
        try {
          const data = await response.json();
          errorMsg = data.detail || data.message || errorMsg;
        } catch (e) {
          errorMsg = await response.text() || errorMsg;
        }
        throw new Error(errorMsg);
      }
      await fetchData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update rule');
    }
  };

  const deleteRule = async (ruleId: string) => {
    if (!confirm('Are you sure you want to delete this rule?')) return;

    try {
      const response = await fetch(`http://localhost:8001/api/v1/factories/${factoryId}/rules/${ruleId}`, {
        method: 'DELETE',
      });

      if (!response.ok) {
        let errorMsg = 'Failed to delete rule';
        try {
          const data = await response.json();
          errorMsg = data.detail || data.message || errorMsg;
        } catch (e) {
          errorMsg = await response.text() || errorMsg;
        }
        throw new Error(errorMsg);
      }
      await fetchData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete rule');
    }
  };

  const acknowledgeAlert = async (alertId: string) => {
    try {
      const response = await fetch(`http://localhost:8001/api/v1/factories/${factoryId}/alerts/${alertId}/acknowledge`, {
        method: 'POST',
      });
      
      if (!response.ok) {
        let errorMsg = 'Failed to acknowledge alert';
        try {
          const data = await response.json();
          errorMsg = data.detail || data.message || errorMsg;
        } catch (e) {
          errorMsg = await response.text() || errorMsg;
        }
        throw new Error(errorMsg);
      }
      await fetchData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to acknowledge alert');
    }
  };

  const resolveAlert = async (alertId: string) => {
    try {
      const response = await fetch(`http://localhost:8001/api/v1/factories/${factoryId}/alerts/${alertId}/resolve`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ notes: 'Resolved by user' }),
      });
      
      if (!response.ok) {
        let errorMsg = 'Failed to resolve alert';
        try {
          const data = await response.json();
          errorMsg = data.detail || data.message || errorMsg;
        } catch (e) {
          errorMsg = await response.text() || errorMsg;
        }
        throw new Error(errorMsg);
      }
      await fetchData();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to resolve alert');
    }
  };

  const getSeverityColor = (severity: string) => {
    switch (severity) {
      case 'critical': return '#ef4444';
      case 'high': return '#f59e0b';
      case 'medium': return '#eab308';
      case 'low': return '#22c55e';
      default: return '#64748b';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active': return '#ef4444';
      case 'acknowledged': return '#f59e0b';
      case 'resolved': return '#22c55e';
      default: return '#64748b';
    }
  };

  const getTypeEmoji = (type: string) => {
    switch (type) {
      case 'alert': return '🔔';
      case 'trigger': return '⚡';
      case 'validation': return '✅';
      default: return '📋';
    }
  };

  const filteredAlerts = filterStatus === 'all'
    ? alerts
    : alerts.filter(a => a.status === filterStatus);

  if (loading) {
    return (
      <div style={{ padding: '2rem', textAlign: 'center' }}>
        <h2>⏳ Loading Rules Engine...</h2>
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
          <h1 style={{ fontSize: '2rem', margin: 0 }}>⚙️ Business Rules Engine</h1>
          <p style={{ color: '#64748b' }}>
            {rules.filter(r => r.is_active).length} active rules · {alerts.filter(a => a.status === 'active').length} active alerts
          </p>
        </div>
        <div style={{ display: 'flex', gap: '1rem', flexWrap: 'wrap' }}>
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
            onClick={handleExecuteRules}
            disabled={executing}
          >
            {executing ? '⏳ Executing...' : '▶️ Execute Rules'}
          </button>
          <button
            style={{
              padding: '0.75rem 1.5rem',
              background: '#22c55e',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              cursor: 'pointer',
              fontWeight: 'bold'
            }}
            onClick={() => {
              setShowNewRule(!showNewRule);
              setSelectedTemplate(null);
            }}
          >
            + New Rule
          </button>
        </div>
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

      {executionResult && (
        <div style={{
          padding: '1rem',
          borderRadius: '8px',
          background: '#f0fdf4',
          border: '1px solid #22c55e',
          marginBottom: '1.5rem'
        }}>
          <h4 style={{ marginBottom: '0.5rem' }}>✅ Execution Results</h4>
          <p>{executionResult.rules_executed} rules executed</p>
          <ul style={{ margin: 0, paddingLeft: '1.5rem' }}>
            {executionResult.results.map((r: any) => (
              <li key={r.rule_id}>
                {r.triggered ? '🔔' : '⏳'} {r.message}
                {r.alert_id && ` (Alert: ${r.alert_id.slice(0, 8)})`}
              </li>
            ))}
          </ul>
          <button
            style={{
              marginTop: '0.5rem',
              padding: '0.3rem 1rem',
              background: '#e2e8f0',
              border: 'none',
              borderRadius: '4px',
              cursor: 'pointer'
            }}
            onClick={() => setExecutionResult(null)}
          >
            Dismiss
          </button>
        </div>
      )}

      {showNewRule && (
        <div style={{
          padding: '1.5rem',
          background: 'white',
          borderRadius: '12px',
          boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
          marginBottom: '2rem'
        }}>
          <h3 style={{ marginBottom: '1rem' }}>📝 Create New Rule</h3>

          <div style={{ marginBottom: '1rem' }}>
            <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.5rem' }}>
              📋 Quick Start Template
            </label>
            <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
              {RULE_TEMPLATES.map((template, idx) => (
                <button
                  key={idx}
                  style={{
                    padding: '0.4rem 0.8rem',
                    background: selectedTemplate === idx ? '#2563eb' : '#f1f5f9',
                    color: selectedTemplate === idx ? 'white' : '#0f172a',
                    border: '1px solid ' + (selectedTemplate === idx ? '#2563eb' : '#e2e8f0'),
                    borderRadius: '6px',
                    cursor: 'pointer',
                    fontSize: '0.8rem',
                    whiteSpace: 'nowrap'
                  }}
                  onClick={() => applyTemplate(idx)}
                >
                  {template.name}
                </button>
              ))}
              <button
                style={{
                  padding: '0.4rem 0.8rem',
                  background: '#ef4444',
                  color: 'white',
                  border: 'none',
                  borderRadius: '6px',
                  cursor: 'pointer',
                  fontSize: '0.8rem'
                }}
                onClick={() => {
                  setSelectedTemplate(null);
                  setNewRule({
                    name: '',
                    description: '',
                    type: 'alert',
                    severity: 'medium',
                    status: 'draft',
                    conditions: [{ field: 'inventory_level', operator: '>', value: '' }],
                    actions: [{ type: 'create_task', parameters: {} }],
                    is_active: true,
                    priority: 1,
                  });
                }}
              >
                ✕ Clear
              </button>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
            <div>
              <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.25rem' }}>Rule Name *</label>
              <input
                placeholder="e.g., Low Inventory Alert"
                value={newRule.name}
                onChange={(e) => setNewRule({ ...newRule, name: e.target.value })}
                style={{ width: '100%', padding: '0.5rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}
              />
            </div>
            <div>
              <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.25rem' }}>Description *</label>
              <input
                placeholder="Describe when this rule triggers"
                value={newRule.description}
                onChange={(e) => setNewRule({ ...newRule, description: e.target.value })}
                style={{ width: '100%', padding: '0.5rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}
              />
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '1rem', marginBottom: '1rem' }}>
            <div>
              <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.25rem' }}>Type</label>
              <select
                value={newRule.type}
                onChange={(e) => setNewRule({ ...newRule, type: e.target.value as any })}
                style={{ width: '100%', padding: '0.5rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}
              >
                {TYPE_OPTIONS.map(t => (
                  <option key={t} value={t}>{t.charAt(0).toUpperCase() + t.slice(1)}</option>
                ))}
              </select>
            </div>
            <div>
              <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.25rem' }}>Severity</label>
              <select
                value={newRule.severity}
                onChange={(e) => setNewRule({ ...newRule, severity: e.target.value as any })}
                style={{ width: '100%', padding: '0.5rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}
              >
                {SEVERITY_OPTIONS.map(s => (
                  <option key={s} value={s}>{s.charAt(0).toUpperCase() + s.slice(1)}</option>
                ))}
              </select>
            </div>
            <div>
              <label style={{ fontWeight: 'bold', display: 'block', marginBottom: '0.25rem' }}>Priority (1=highest)</label>
              <input
                type="number"
                min="1"
                max="10"
                value={newRule.priority || 1}
                onChange={(e) => setNewRule({ ...newRule, priority: parseInt(e.target.value) || 1 })}
                style={{ width: '100%', padding: '0.5rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}
              />
            </div>
          </div>

          <div style={{ marginBottom: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h4 style={{ margin: '0.5rem 0' }}>Conditions (ALL must be true)</h4>
              <button
                onClick={addCondition}
                style={{ padding: '0.3rem 0.8rem', background: '#3b82f6', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}
              >
                + Add Condition
              </button>
            </div>
            {newRule.conditions?.map((cond, idx) => (
              <div key={idx} style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem', alignItems: 'center', flexWrap: 'wrap' }}>
                <select
                  value={cond.field}
                  onChange={(e) => updateCondition(idx, 'field', e.target.value)}
                  style={{ padding: '0.3rem', borderRadius: '4px', border: '1px solid #e2e8f0', minWidth: '150px' }}
                >
                  {FIELD_OPTIONS.map(f => (
                    <option key={f} value={f}>{f.replace(/_/g, ' ')}</option>
                  ))}
                </select>
                <select
                  value={cond.operator}
                  onChange={(e) => updateCondition(idx, 'operator', e.target.value)}
                  style={{ padding: '0.3rem', borderRadius: '4px', border: '1px solid #e2e8f0' }}
                >
                  {OPERATOR_OPTIONS.map(o => (
                    <option key={o} value={o}>{o}</option>
                  ))}
                </select>
                <input
                  placeholder="Value"
                  value={cond.value}
                  onChange={(e) => updateCondition(idx, 'value', e.target.value)}
                  style={{ padding: '0.3rem', borderRadius: '4px', border: '1px solid #e2e8f0', width: '120px' }}
                />
                <input
                  placeholder="Unit (optional)"
                  value={cond.unit || ''}
                  onChange={(e) => updateCondition(idx, 'unit', e.target.value)}
                  style={{ padding: '0.3rem', borderRadius: '4px', border: '1px solid #e2e8f0', width: '80px' }}
                />
                <button
                  onClick={() => removeCondition(idx)}
                  style={{ padding: '0.3rem 0.6rem', background: '#ef4444', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}
                >
                  ✕
                </button>
              </div>
            ))}
          </div>

          <div style={{ marginBottom: '1rem' }}>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <h4 style={{ margin: '0.5rem 0' }}>Actions</h4>
              <button
                onClick={addAction}
                style={{ padding: '0.3rem 0.8rem', background: '#22c55e', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}
              >
                + Add Action
              </button>
            </div>
            {newRule.actions?.map((action, idx) => (
              <div key={idx} style={{ display: 'flex', gap: '0.5rem', marginBottom: '0.5rem', alignItems: 'center', flexWrap: 'wrap' }}>
                <select
                  value={action.type}
                  onChange={(e) => updateAction(idx, 'type', e.target.value)}
                  style={{ padding: '0.3rem', borderRadius: '4px', border: '1px solid #e2e8f0' }}
                >
                  <option value="create_task">Create Task</option>
                  <option value="send_notification">Send Notification</option>
                  <option value="update_status">Update Status</option>
                </select>
                <input
                  placeholder="Description"
                  value={action.parameters?.description || ''}
                  onChange={(e) => {
                    const newActions = [...(newRule.actions || [])];
                    newActions[idx] = { ...action, parameters: { ...action.parameters, description: e.target.value } };
                    setNewRule({ ...newRule, actions: newActions });
                  }}
                  style={{ padding: '0.3rem', borderRadius: '4px', border: '1px solid #e2e8f0', flex: 1 }}
                />
                <button
                  onClick={() => removeAction(idx)}
                  style={{ padding: '0.3rem 0.6rem', background: '#ef4444', color: 'white', border: 'none', borderRadius: '4px', cursor: 'pointer' }}
                >
                  ✕
                </button>
              </div>
            ))}
          </div>

          <div style={{ display: 'flex', gap: '1rem', marginTop: '1rem' }}>
            <button
              onClick={handleCreateRule}
              style={{
                padding: '0.75rem 2rem',
                background: '#22c55e',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer',
                fontWeight: 'bold'
              }}
            >
              💾 Save Rule
            </button>
            <button
              onClick={() => {
                setShowNewRule(false);
                setSelectedTemplate(null);
                setError(null);
              }}
              style={{
                padding: '0.75rem 2rem',
                background: '#ef4444',
                color: 'white',
                border: 'none',
                borderRadius: '8px',
                cursor: 'pointer'
              }}
            >
              Cancel
            </button>
          </div>
        </div>
      )}

      <div style={{ marginBottom: '2rem' }}>
        <h2 style={{ fontSize: '1.25rem', marginBottom: '1rem' }}>📋 Rules ({rules.length})</h2>
        <div style={{ overflowX: 'auto' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
            <thead>
              <tr style={{ background: '#f1f5f9' }}>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Name / Type</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Severity</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Status</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Triggers</th>
                <th style={{ padding: '0.75rem', textAlign: 'left' }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {rules.map(rule => (
                <tr key={rule.id}>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <div style={{ fontWeight: 'bold' }}>
                      {getTypeEmoji(rule.type)} {rule.name}
                    </div>
                    <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{rule.description}</div>
                    <div style={{ fontSize: '0.75rem', color: '#94a3b8', marginTop: '0.25rem' }}>
                      {rule.conditions.length} condition(s) · {rule.actions.length} action(s)
                    </div>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <span style={{
                      padding: '0.2rem 0.6rem',
                      borderRadius: '999px',
                      fontSize: '0.75rem',
                      fontWeight: 'bold',
                      background: getSeverityColor(rule.severity),
                      color: 'white'
                    }}>
                      {rule.severity}
                    </span>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.25rem' }}>
                      <span style={{
                        padding: '0.2rem 0.6rem',
                        borderRadius: '999px',
                        fontSize: '0.75rem',
                        background: rule.is_active ? '#dcfce7' : '#fee2e2',
                        color: rule.is_active ? '#166534' : '#991b1b'
                      }}>
                        {rule.is_active ? '✅ Active' : '⛔ Inactive'}
                      </span>
                      <button
                        style={{
                          padding: '0.2rem 0.6rem',
                          fontSize: '0.7rem',
                          background: rule.is_active ? '#f59e0b' : '#22c55e',
                          color: 'white',
                          border: 'none',
                          borderRadius: '4px',
                          cursor: 'pointer'
                        }}
                        onClick={() => toggleRuleStatus(rule.id, rule.is_active)}
                      >
                        {rule.is_active ? 'Deactivate' : 'Activate'}
                      </button>
                    </div>
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', textAlign: 'center' }}>
                    {rule.trigger_count || 0}
                  </td>
                  <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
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
                      onClick={() => deleteRule(rule.id)}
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

      <div>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h2 style={{ fontSize: '1.25rem', margin: 0 }}>🔔 Alerts ({alerts.length})</h2>
          <div style={{ display: 'flex', gap: '0.5rem' }}>
            <select
              value={filterStatus}
              onChange={(e) => setFilterStatus(e.target.value)}
              style={{ padding: '0.3rem 0.6rem', borderRadius: '6px', border: '1px solid #e2e8f0' }}
            >
              <option value="all">All</option>
              <option value="active">Active</option>
              <option value="acknowledged">Acknowledged</option>
              <option value="resolved">Resolved</option>
            </select>
          </div>
        </div>

        {filteredAlerts.length === 0 ? (
          <div style={{
            padding: '2rem',
            textAlign: 'center',
            color: '#64748b',
            background: '#f8fafc',
            borderRadius: '12px'
          }}>
            ✅ No alerts found
          </div>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
              <thead>
                <tr style={{ background: '#f1f5f9' }}>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Title / Severity</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Status</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Triggered</th>
                  <th style={{ padding: '0.75rem', textAlign: 'left' }}>Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredAlerts.map(alert => (
                  <tr key={alert.id}>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      <div style={{ fontWeight: 'bold' }}>{alert.title}</div>
                      <div style={{ fontSize: '0.75rem', color: '#64748b' }}>{alert.description}</div>
                      <div style={{ marginTop: '0.25rem' }}>
                        <span style={{
                          padding: '0.15rem 0.5rem',
                          borderRadius: '999px',
                          fontSize: '0.7rem',
                          fontWeight: 'bold',
                          background: getSeverityColor(alert.severity),
                          color: 'white'
                        }}>
                          {alert.severity}
                        </span>
                      </div>
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      <span style={{
                        padding: '0.2rem 0.6rem',
                        borderRadius: '999px',
                        fontSize: '0.75rem',
                        background: getStatusColor(alert.status),
                        color: 'white'
                      }}>
                        {alert.status}
                      </span>
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontSize: '0.8rem' }}>
                      {new Date(alert.triggered_at).toLocaleString()}
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      <div style={{ display: 'flex', gap: '0.5rem', flexWrap: 'wrap' }}>
                        {alert.status === 'active' && (
                          <button
                            style={{
                              padding: '0.2rem 0.6rem',
                              background: '#f59e0b',
                              color: 'white',
                              border: 'none',
                              borderRadius: '4px',
                              cursor: 'pointer',
                              fontSize: '0.75rem'
                            }}
                            onClick={() => acknowledgeAlert(alert.id)}
                          >
                            Acknowledge
                          </button>
                        )}
                        {alert.status !== 'resolved' && (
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
                            onClick={() => resolveAlert(alert.id)}
                          >
                            Resolve
                          </button>
                        )}
                      </div>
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