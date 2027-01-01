# FlowDesk

Enterprise Workflow and Approval Automation Platform

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)](https://www.docker.com/)

---

## Overview

FlowDesk automates internal company request and approval processes including purchase requests, expense reimbursements, and access requests with configurable multi-stage approval workflows.

### Key Features

- Multi-stage approval workflows (Manager → Finance → Admin)
- Three request types: Purchase, Reimbursement, Access
- Role-based authorization (Employee, Manager, Finance, Administrator)
- Configurable approval policies and thresholds
- Complete audit trail
- Microsoft Power Platform integration
- Real-time notifications (Email, Teams)
- Analytics and reporting dashboards

---

## Architecture

Microservices architecture with two independently deployable services:

```
┌─────────────────┐     ┌──────────────────┐
│   Power Apps    │     │  React Dashboard │
│  (Employees)    │     │  (Management)    │
└────────┬────────┘     └────────┬─────────┘
         │                       │
         └──────────┬────────────┘
                    │
         ┌──────────▼──────────┐
         │  Caddy Reverse Proxy │
         └──────────┬───────────┘
                    │
         ┌──────────┼──────────────┐
         │          │              │
┌────────▼────────┐ │ ┌───────────▼──────────┐
│ Workflow Service│ │ │ Notification Service │
│    (FastAPI)    │ │ │      (FastAPI)       │
└────────┬────────┘ │ └───────────┬──────────┘
         │          │             │
┌────────▼────────┐ │ ┌───────────▼──────────┐
│  PostgreSQL     │ │ │    PostgreSQL        │
│  (Workflow DB)  │ │ │ (Notification DB)    │
└─────────────────┘ │ └──────────────────────┘
                    │
         ┌──────────▼──────────┐
         │   Redis Streams     │
         │   (Event Bus)       │
         └─────────────────────┘
```

**Services communicate via Redis Streams** (event-driven, async, fault-tolerant)

---

## Technology Stack

### Backend
- Python 3.11+ / FastAPI
- SQLAlchemy (async ORM)
- Alembic (migrations)
- PostgreSQL 15+
- Redis 7+ Streams
- Pydantic (validation)

### Frontend
- React 18 / TypeScript
- Vite
- TailwindCSS
- React Router
- TanStack Query

### Microsoft Power Platform
- Power Apps (employee interface)
- Power Automate (approval orchestration)
- Custom Connector (API integration)
- Microsoft Entra ID (OAuth 2.0)

### Infrastructure
- Docker / Docker Compose
- Prometheus (metrics)
- Grafana (dashboards)
- OpenTelemetry (tracing)
- Jaeger (trace visualization)
- Caddy (reverse proxy)

### Testing
- Pytest (backend)
- Vitest (frontend)
- React Testing Library
- Playwright (E2E)

---

## Quick Start

### Prerequisites
- Docker Desktop 20.10+
- Docker Compose 2.0+
- Python 3.11+ (for local dev)
- Node.js 18+ (for frontend dev)

### Run with Docker Compose

```bash
# Clone repository
git clone <repo-url>
cd flowdesk

# Copy environment file
cp .env.example .env

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec workflow-service alembic upgrade head

# Access services
# Workflow API: http://localhost:8000/api/v1/docs
# Grafana: http://localhost:3000 (admin/admin)
# Prometheus: http://localhost:9090
# Jaeger: http://localhost:16686
```

### Local Development

**Backend (Workflow Service):**
```bash
cd services/workflow-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements-dev.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Tests:**
```bash
# Backend tests
cd services/workflow-service
pytest

# Frontend tests
cd frontend
npm test
```

---

## API Documentation

Once running:
- **Swagger UI:** http://localhost:8000/api/v1/docs
- **ReDoc:** http://localhost:8000/api/v1/redoc

### Key Endpoints

```
POST   /api/v1/auth/login
POST   /api/v1/requests/purchase
POST   /api/v1/requests/reimbursement
POST   /api/v1/requests/access
POST   /api/v1/requests/{id}/approve
POST   /api/v1/requests/{id}/reject
GET    /api/v1/approvals/pending
GET    /api/v1/analytics/dashboard
```

---

## Database Schema

**Workflow Service (12 tables):**
- `users`, `departments`, `role_assignments` (auth & org)
- `requests`, `purchase_request_details`, `reimbursement_details`, `access_request_details` (requests)
- `approval_policies`, `approval_steps` (approvals)
- `audit_logs` (audit trail)
- `outbox_events`, `idempotency_records` (event publishing)

**Notification Service (3 tables):**
- `notification_events`, `notification_templates`, `notification_deliveries`

---

## Microservices Design

### Workflow Service
- Request lifecycle management
- Approval orchestration
- Policy enforcement
- Event publishing (transactional outbox)

### Notification Service
- Event consumption (Redis Streams)
- Multi-channel delivery (Email, Teams)
- Retry logic with exponential backoff
- Idempotent event processing

**Communication:** Event-driven via Redis Streams (no direct database access between services)

---

## Security

- Microsoft Entra ID OAuth 2.0 (production)
- JWT authentication (1-hour expiry)
- Role-based access control (RBAC)
- Department-level isolation
- Input validation (Pydantic)
- Password hashing (bcrypt)
- Audit logging
- Rate limiting
- CORS configuration

---

## Monitoring

### Prometheus Metrics
- `http_requests_total`
- `http_request_duration_seconds`
- `workflow_requests_total`
- `notification_deliveries_total`

### Grafana Dashboards
- System overview
- Workflow service metrics
- Notification service metrics

### Distributed Tracing
- OpenTelemetry instrumentation
- Jaeger UI for trace visualization
- Cross-service request tracing

---

## Testing

```bash
# Backend tests (Pytest)
cd services/workflow-service
pytest --cov=app --cov-report=html

# Frontend tests (Vitest)
cd frontend
npm test -- --coverage

# E2E tests (Playwright)
cd tests/e2e
playwright test
```

**Coverage Target:** 80%

---

## Deployment

### Docker Build
```bash
docker-compose build
docker-compose push
```

### AWS Deployment
See [docs/deployment.md](docs/deployment.md) for AWS deployment instructions.

**Components:**
- RDS PostgreSQL (Multi-AZ)
- ElastiCache Redis
- EC2 / ECS for services
- Application Load Balancer
- S3 (document storage)
- CloudWatch (monitoring)

---

## Project Structure

```
flowdesk/
├── services/
│   ├── workflow-service/      # Core workflow logic
│   └── notification-service/  # Notification delivery
├── frontend/                  # React dashboard
├── power-platform/            # Power Apps, Power Automate
├── infrastructure/            # Docker, Prometheus, Grafana
├── tests/                     # Integration, contract, E2E tests
├── docs/                      # Technical documentation
└── docker-compose.yml
```

---

## Documentation

- [Requirements](docs/requirements.md)
- [Architecture](docs/architecture.md)
- [Microservices Design](docs/microservices.md)
- [Power Platform Setup](power-platform/README.md)

---

## License

MIT License - See [LICENSE](LICENSE) file for details

---

## Contact

For questions or contributions, please open an issue.
