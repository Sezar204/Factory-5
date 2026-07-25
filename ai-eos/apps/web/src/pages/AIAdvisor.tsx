import React, { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';

interface MemoryItem {
  id: string;
  factory_id: string;
  key: string;
  value: any;
  confidence: number;
  created_at: string;
}

interface RecommendationResponse {
  id: string;
  recommendation: string;
  explanation: string;
  confidence: number;
  evidence: string[];
  sources: string[];
  generated_at: string;
}

export default function AIAdvisor() {
  const { factoryId } = useParams<{ factoryId: string }>();
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [recommendation, setRecommendation] = useState<RecommendationResponse | null>(null);
  const [memories, setMemories] = useState<MemoryItem[]>([]);
  const [newMemoryKey, setNewMemoryKey] = useState('');
  const [newMemoryValue, setNewMemoryValue] = useState('');
  const [error, setError] = useState<string | null>(null);

  const fetchMemories = async () => {
    try {
      const response = await fetch(`http://localhost:8001/api/v1/factories/${factoryId}/ai/memory`);
      if (response.ok) {
        const data = await response.json();
        setMemories(data);
      }
    } catch (err) {
      console.error('Failed to fetch memories:', err);
    }
  };

  useEffect(() => {
    fetchMemories();
  }, [factoryId]);

  const generateRecommendation = async () => {
    setGenerating(true);
    setError(null);
    try {
      const response = await fetch(`http://localhost:8001/api/v1/factories/${factoryId}/ai/recommend`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          factory_id: factoryId,  // ✅ أضف هذا
          context: {},
          temperature: 0.7,
          max_tokens: 1024,
        }),
      });

      if (!response.ok) {
        throw new Error('Failed to generate recommendation');
      }

      const data = await response.json();
      setRecommendation(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to generate recommendation');
    } finally {
      setGenerating(false);
    }
  };

  const addMemory = async () => {
    if (!newMemoryKey || !newMemoryValue) {
      setError('Please enter both key and value');
      return;
    }

    try {
      const response = await fetch(
        `http://localhost:8001/api/v1/factories/${factoryId}/ai/memory?key=${encodeURIComponent(newMemoryKey)}&value=${encodeURIComponent(newMemoryValue)}`,
        { method: 'POST' }
      );

      if (!response.ok) {
        throw new Error('Failed to add memory');
      }

      setNewMemoryKey('');
      setNewMemoryValue('');
      await fetchMemories();
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add memory');
    }
  };

  return (
    <div style={{ padding: '2rem', maxWidth: '1200px', margin: '0 auto' }}>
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

      <h1 style={{ fontSize: '2rem', marginBottom: '0.5rem' }}>🤖 AI Advisor</h1>
      <p style={{ color: '#64748b', marginBottom: '2rem' }}>
        Get intelligent recommendations based on your operational data
      </p>

      {/* Error Message */}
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

      {/* Generate Recommendation */}
      <div style={{
        padding: '1.5rem',
        background: 'white',
        borderRadius: '12px',
        boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
        marginBottom: '2rem'
      }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h2 style={{ margin: 0, fontSize: '1.25rem' }}>💡 Generate Recommendation</h2>
          <button
            style={{
              padding: '0.75rem 1.5rem',
              background: '#8b5cf6',
              color: 'white',
              border: 'none',
              borderRadius: '8px',
              cursor: 'pointer',
              fontWeight: 'bold'
            }}
            onClick={generateRecommendation}
            disabled={generating}
          >
            {generating ? '⏳ Generating...' : '🚀 Generate'}
          </button>
        </div>

        {recommendation && (
          <div style={{
            padding: '1rem',
            background: '#f8fafc',
            borderRadius: '8px',
            border: '1px solid #e2e8f0'
          }}>
            <div style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: '1rem',
              flexWrap: 'wrap',
              gap: '0.5rem'
            }}>
              <span style={{ fontWeight: 'bold' }}>
                Confidence: {recommendation.confidence}%
              </span>
              <span style={{ fontSize: '0.875rem', color: '#64748b' }}>
                Generated: {new Date(recommendation.generated_at).toLocaleString()}
              </span>
            </div>

            <div style={{ whiteSpace: 'pre-wrap', fontSize: '0.95rem', lineHeight: '1.6' }}>
              {recommendation.recommendation}
            </div>

            <div style={{ marginTop: '1rem', paddingTop: '1rem', borderTop: '1px solid #e2e8f0' }}>
              <div style={{ fontSize: '0.875rem', color: '#64748b' }}>
                <strong>Evidence:</strong> {recommendation.evidence.join(', ')}
              </div>
              <div style={{ fontSize: '0.875rem', color: '#64748b' }}>
                <strong>Sources:</strong> {recommendation.sources.join(', ')}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* AI Memory */}
      <div style={{
        padding: '1.5rem',
        background: 'white',
        borderRadius: '12px',
        boxShadow: '0 1px 3px rgba(0,0,0,0.1)',
        marginBottom: '2rem'
      }}>
        <h2 style={{ fontSize: '1.25rem', marginBottom: '1rem' }}>🧠 AI Memory</h2>
        <p style={{ color: '#64748b', fontSize: '0.875rem', marginBottom: '1rem' }}>
          The AI remembers user preferences and past decisions to improve recommendations.
        </p>

        <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem', flexWrap: 'wrap' }}>
          <input
            placeholder="Key (e.g., 'preferred_risk_level')"
            value={newMemoryKey}
            onChange={(e) => setNewMemoryKey(e.target.value)}
            style={{
              flex: 1,
              minWidth: '200px',
              padding: '0.5rem',
              borderRadius: '6px',
              border: '1px solid #e2e8f0'
            }}
          />
          <input
            placeholder="Value (e.g., 'low')"
            value={newMemoryValue}
            onChange={(e) => setNewMemoryValue(e.target.value)}
            style={{
              flex: 1,
              minWidth: '150px',
              padding: '0.5rem',
              borderRadius: '6px',
              border: '1px solid #e2e8f0'
            }}
          />
          <button
            style={{
              padding: '0.5rem 1.5rem',
              background: '#22c55e',
              color: 'white',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer',
              fontWeight: 'bold'
            }}
            onClick={addMemory}
          >
            Add Memory
          </button>
        </div>

        {memories.length === 0 ? (
          <p style={{ color: '#94a3b8', textAlign: 'center', padding: '1rem' }}>
            No memories yet. Add your first memory above.
          </p>
        ) : (
          <div style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '0.875rem' }}>
              <thead>
                <tr style={{ background: '#f1f5f9' }}>
                  <th style={{ padding: '0.5rem 0.75rem', textAlign: 'left' }}>Key</th>
                  <th style={{ padding: '0.5rem 0.75rem', textAlign: 'left' }}>Value</th>
                  <th style={{ padding: '0.5rem 0.75rem', textAlign: 'left' }}>Confidence</th>
                  <th style={{ padding: '0.5rem 0.75rem', textAlign: 'left' }}>Created</th>
                </tr>
              </thead>
              <tbody>
                {memories.map(memory => (
                  <tr key={memory.id}>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontWeight: 'bold' }}>
                      {memory.key}
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      {typeof memory.value === 'object' ? JSON.stringify(memory.value) : memory.value}
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0' }}>
                      {memory.confidence}%
                    </td>
                    <td style={{ padding: '0.5rem 0.75rem', borderBottom: '1px solid #e2e8f0', fontSize: '0.8rem' }}>
                      {new Date(memory.created_at).toLocaleString()}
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