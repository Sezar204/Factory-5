# AI-EOS Platform

## Artificial Intelligence Enterprise Operating System

### Mission

Transform operational factory data into explainable, evidence-based decisions through continuously evolving organizational knowledge.

### Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd ai-eos

# Setup development environment
make setup

# Run all services locally
make run

# Run tests
make test

# Build everything
make build
```

### Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11+ / FastAPI / PostgreSQL |
| Frontend | React 18+ / TypeScript / Vite |
| AI | OpenAI (with abstraction layer) |
| Infrastructure | Docker / Kubernetes / OpenTelemetry |

### Architecture

- **DDD + Clean Architecture + CQRS + Event-Driven**
- **Factory Isolation:** Each factory is completely isolated
- **Human-in-the-Loop:** System recommends, human decides
- **Operational Model:** Source of truth for all analytics and decisions
