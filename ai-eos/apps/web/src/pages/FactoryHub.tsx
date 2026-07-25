import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import "./FactoryHub.css";
import logo from '../assets/logo.svg';

interface FactoryStatus {
  overall_health: string;
  sales_status: string;
  production_status: string;
  inventory_status: string;
  purchasing_status: string;
  maintenance_status: string;
}

interface Factory {
  id: string;
  name: string;
  code: string;
  description?: string;
  status: FactoryStatus;
  data_quality_score: number;
  last_import?: string;
  last_backup?: string;
  created_at: string;
  updated_at: string;
  is_active: boolean;
}

function getHealthClass(health: string): string {
  switch (health.toLowerCase()) {
    case "healthy":
      return "health-healthy";
    case "warning":
      return "health-warning";
    case "critical":
      return "health-critical";
    default:
      return "health-unknown";
  }
}

function formatDate(dateStr?: string): string {
  if (!dateStr) return "N/A";
  return new Date(dateStr).toLocaleDateString(undefined, {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
}

export default function FactoryHub() {
  const navigate = useNavigate();
  const [factories, setFactories] = useState<Factory[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function fetchFactories() {
      try {
        const token = localStorage.getItem("access_token");
        const headers: HeadersInit = token ? { Authorization: `Bearer ${token}` } : {};
        const response = await fetch("/api/v1/factories", { headers });
        if (!response.ok) {
          throw new Error(`Failed to fetch factories (${response.status})`);
        }
        const data: Factory[] = await response.json();
        setFactories(data);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Unknown error");
      } finally {
        setLoading(false);
      }
    }

    fetchFactories();
  }, []);

  if (loading) {
    return (
      <div className="factory-hub">
        <div className="factory-hub__loading">Loading factories...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="factory-hub">
        <div className="factory-hub__error">Error: {error}</div>
      </div>
    );
  }

  return (
    <div className="factory-hub">
      <header className="factory-hub__header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
          <img src={logo} alt="AI-EOS" style={{ height: '50px' }} />
          <div>
            <h1>AI-EOS</h1>
            <p>Artificial Intelligence Enterprise Operating System</p>
          </div>
        </div>
      </header>

      <div className="factory-hub__grid">
        {factories.map((factory) => (
          <article
            key={factory.id}
            className={`executive-card ${getHealthClass(factory.status.overall_health)}`}
          >
            <div className="executive-card__header">
              <div>
                <h2>{factory.name}</h2>
                <span className="executive-card__code">{factory.code}</span>
              </div>
              <span
                className={`executive-card__health ${getHealthClass(factory.status.overall_health)}`}
              >
                {factory.status.overall_health}
              </span>
            </div>

            {factory.description && (
              <p className="executive-card__description">{factory.description}</p>
            )}

            <div className="executive-card__indicators">
              <div className="indicator">
                <span className="indicator__label">Sales</span>
                <span className="indicator__value">{factory.status.sales_status}</span>
              </div>
              <div className="indicator">
                <span className="indicator__label">Production</span>
                <span className="indicator__value">{factory.status.production_status}</span>
              </div>
              <div className="indicator">
                <span className="indicator__label">Inventory</span>
                <span className="indicator__value">{factory.status.inventory_status}</span>
              </div>
              <div className="indicator">
                <span className="indicator__label">Purchasing</span>
                <span className="indicator__value">{factory.status.purchasing_status}</span>
              </div>
              <div className="indicator">
                <span className="indicator__label">Maintenance</span>
                <span className="indicator__value">{factory.status.maintenance_status}</span>
              </div>
            </div>

            <div className="executive-card__metrics">
              <div className="metric">
                <span className="metric__label">Data Quality</span>
                <span className="metric__value">{factory.data_quality_score}%</span>
              </div>
              <div className="metric">
                <span className="metric__label">Last Import</span>
                <span className="metric__value">{formatDate(factory.last_import)}</span>
              </div>
            </div>

            <button 
              type="button" 
              className="executive-card__action"
              onClick={() => navigate(`/factory/${factory.id}`)}
            >
              Open Factory
            </button>
          </article>
        ))}
      </div>

      <footer className="factory-hub__footer">
        <button type="button" className="factory-hub__create-btn">
          Create Factory
        </button>
      </footer>
    </div>
  );
}