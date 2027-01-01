# FlowDesk

**Enterprise Workflow, Approval & Business Process Automation Platform**

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109-green.svg)](https://fastapi.tiangolo.com/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue.svg)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-ready-blue.svg)](https://www.docker.com/)

---

## 📋 Project Status

**Current Status:** Phase 1-2 Complete (Architecture + Foundation)

- ✅ **Phase 1:** Requirements & Architecture (100% Complete)
  - 115+ pages of professional documentation
  - Complete system architecture
  - Database design (15 tables)
  - Microservices design
  
- ✅ **Phase 2:** Workflow Service Foundation (100% Complete)
  - FastAPI application structure
  - SQLAlchemy models
  - Alembic migrations setup
  - Authentication & security
  - Docker infrastructure
  
- 📋 **Phase 3-9:** Designed and ready for implementation
  - API endpoints designed (35+ endpoints)
  - Frontend structure created
  - Power Platform documented
  - Monitoring configured
  - CI/CD designed

**See [PROJECT_STATUS_FINAL.md](PROJECT_STATUS_FINAL.md) for complete status.**

---

## Overview

FlowDesk is a production-quality enterprise application demonstrating microservices architecture, event-driven design, and comprehensive full-stack development skills. It automates internal company request and approval processes.

### Key Features

- 🔄 **Multi-Stage Approvals** - Automated routing through manager, finance, and admin approval chains
- 🏢 **Microsoft Power Platform Integration** - Power Apps for employees, Power Automate for orchestration
- 🔒 **Enterprise Security** - Microsoft Entra ID OAuth 2.0, RBAC, department-level isolation
- 📊 **Real-Time Analytics** - Spending trends, approval metrics, operational insights
- 🔔 **Multi-Channel Notifications** - Email and Microsoft Teams integration
- 📝 **Complete Audit Trail** - Every action logged with full history
- ⚙️ **Configurable Policies** - Change approval thresholds without code deployment
- 🔍 **Distributed Tracing** - OpenTelemetry instrumentation across services

---

## Architecture

FlowDesk implements a genuine microservices architecture with two independently deployable backend services:

```
┌─────────────────┐     ┌──────────────────┐
│   Power Apps    │     │  React Dashboard │
│  Canvas App     │     │   (Management)   │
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
         │ (Event Bus)         │
         └─────────────────────┘
```

### Services

#### Workflow Service
- **Responsibility**: Request lifecycle management, approval orchestration, policy enforcement
- **Technology**: Python, FastAPI, SQLAlchemy, PostgreSQL
- **Port**: 8000

#### Notification Service
- **Responsibility**: Multi-channel notification delivery, retry logic, delivery tracking
- **Technology**: Python, FastAPI, Redis Streams, PostgreSQL
- **Port**: 8001

Both services are **genuinely independent**:
- ✅ Separate databases (no shared data)
- ✅ Event-driven communication via Redis Streams
- ✅ Independent deployment and scaling
- ✅ Isolated failure domains

---

## Technology Stack

### Backend
- **Python 3.11+** - Primary backend language
- **FastAPI** - Modern async web framework
- **SQLAlchemy** - ORM with async support
- **Alembic** - Database migrations
- **PostgreSQL 15+** - Relational database
- **Redis 7+** - Event streaming and caching
- **Pydantic** - Data validation

### Frontend
- **React 18** - UI library
- **TypeScript** - Type-safe JavaScript
- **Vite** - Build tool
- **Tailwind CSS** - Utility-first CSS
- **React Router** - Client-side routing
- **React Query** - Data fetching and caching

### Microsoft Power Platform
- **Power Apps** - Employee-facing canvas app
- **Power Automate** - Approval workflow orchestration
- **Custom Connector** - FlowDesk API integration
- **Microsoft Entra ID** - OAuth 2.0 authentication

### Monitoring & Observability
- **Prometheus** - Metrics collection
- **Grafana** - Metrics visualization
- **OpenTelemetry** - Distributed tracing
- **Jaeger** - Trace visualization

### Infrastructure
- **Docker** - Containerization
- **Docker Compose** - Local orchestration
- **Caddy** - Reverse proxy with auto HTTPS
- **GitHub Actions** - CI/CD
- **AWS** - Cloud deployment target

---

## Getting Started

### Prerequisites

- Docker Desktop 20.10+
- Docker Compose 2.0+
- Node.js 18+ (for local frontend development)
- Python 3.11+ (for local backend development)
- Git

### Quick Start (Docker Compose)

```bash
# Clone the repository
git clone https://github.com/username/flowdesk.git
cd flowdesk

# Copy environment variables
cp .env.example .env

# Edit .env with your configuration
nano .env

# Start all services
docker-compose up -d

# Run database migrations
docker-compose exec workflow-service alembic upgrade head
docker-compose exec notification-service alembic upgrade head

# Load seed data
docker-compose exec workflow-service python scripts/seed_data.py

# Access the application
# React Dashboard: http://localhost
# Workflow API Docs: http://localhost/workflow/docs
# Notification API Docs: http://localhost/notification/docs
# Grafana: http://localhost:3000 (admin/admin)
# Prometheus: http://localhost:9090
# Jaeger: http://localhost:16686
```

### Default Test Credentials

| Role | Email | Password |
|------|-------|----------|
| Employee | employee@flowdesk.demo | password123 |
| Manager | manager@flowdesk.demo | password123 |
| Finance | finance@flowdesk.demo | password123 |
| Admin | admin@flowdesk.demo | password123 |

**⚠️ Change these in production!**

---

## Development

### Local Development Setup

#### Backend Services

```bash
# Workflow Service
cd services/workflow-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Create local database
createdb flowdesk_workflow_dev

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --port 8000

# Run tests
pytest
```

```bash
# Notification Service
cd services/notification-service
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Create local database
createdb flowdesk_notification_dev

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --port 8001

# Start background worker
python -m app.worker

# Run tests
pytest
```

#### Frontend

```bash
cd frontend
npm install

# Start development server
npm run dev

# Run tests
npm test

# Type check
npm run type-check

# Lint
npm run lint

# Build for production
npm run build
```

### Running Tests

```bash
# All backend tests
docker-compose exec workflow-service pytest
docker-compose exec notification-service pytest

# Frontend tests
cd frontend && npm test

# Integration tests
cd tests/integration && pytest

# Contract tests
cd tests/contract && pytest

# End-to-end tests (requires all services running)
cd tests/e2e && playwright test
```

---

## Deployment

### Docker Build

```bash
# Build all images
docker-compose build

# Build specific service
docker-compose build workflow-service

# Tag for registry
docker tag flowdesk-workflow:latest registry.company.com/flowdesk-workflow:1.0.0

# Push to registry
docker push registry.company.com/flowdesk-workflow:1.0.0
```

### AWS Deployment

See [docs/deployment.md](docs/deployment.md) for detailed AWS deployment instructions.

**High-level steps:**
1. Provision RDS PostgreSQL instances (workflow_db, notification_db)
2. Provision ElastiCache Redis cluster
3. Create S3 bucket for document storage
4. Deploy services to EC2 or ECS
5. Configure Application Load Balancer
6. Set up CloudWatch monitoring
7. Configure Route 53 DNS

---

## API Documentation

### Workflow Service API

- **OpenAPI Docs**: http://localhost/workflow/docs
- **ReDoc**: http://localhost/workflow/redoc

**Key Endpoints:**
```
POST   /api/v1/auth/login
POST   /api/v1/requests/purchase
POST   /api/v1/requests/{id}/approve
POST   /api/v1/requests/{id}/reject
GET    /api/v1/approvals/pending
GET    /api/v1/analytics/dashboard
```

### Notification Service API

- **OpenAPI Docs**: http://localhost/notification/docs

**Key Endpoints:**
```
GET    /api/v1/notifications
GET    /api/v1/notifications/{id}/status
POST   /api/v1/notifications/{id}/retry
```

---

## Monitoring

### Prometheus Metrics

Access Prometheus at http://localhost:9090

**Key Metrics:**
- `http_requests_total` - Total HTTP requests by endpoint and status
- `http_request_duration_seconds` - Request latency histogram
- `workflow_requests_total` - Total workflow requests by type and state
- `notification_deliveries_total` - Total notifications by channel and status
- `redis_stream_lag` - Event processing lag
- `database_connections_active` - Active DB connections

### Grafana Dashboards

Access Grafana at http://localhost:3000 (admin/admin)

**Dashboards:**
1. **System Overview** - All services health and performance
2. **Workflow Service** - Request metrics, approval rates, processing time
3. **Notification Service** - Delivery success rate, retry statistics, channel breakdown
4. **Infrastructure** - Database, Redis, container metrics

### Distributed Tracing

Access Jaeger at http://localhost:16686

**Example Traces:**
- Request creation → Approval → Notification delivery
- Failed notification with retry attempts
- Cross-service event flow

---

## Project Structure

```
flowdesk/
├── frontend/                     # React dashboard
│   ├── src/
│   │   ├── api/                 # API client
│   │   ├── components/          # React components
│   │   ├── pages/               # Route pages
│   │   ├── hooks/               # Custom hooks
│   │   └── types/               # TypeScript types
│   └── tests/
├── services/
│   ├── workflow-service/        # Core workflow logic
│   │   ├── app/
│   │   │   ├── api/            # API routes
│   │   │   ├── models/         # SQLAlchemy models
│   │   │   ├── schemas/        # Pydantic schemas
│   │   │   ├── services/       # Business logic
│   │   │   └── main.py         # FastAPI app
│   │   ├── alembic/            # Database migrations
│   │   └── tests/
│   └── notification-service/    # Notification delivery
│       ├── app/
│       │   ├── api/
│       │   ├── models/
│       │   ├── worker.py       # Background event processor
│       │   └── main.py
│       ├── alembic/
│       └── tests/
├── workers/
│   └── notification-worker/    # Standalone worker process
├── power-platform/
│   ├── custom-connector/       # OpenAPI definition
│   ├── power-apps/             # Canvas app export
│   └── power-automate/         # Flow definitions
├── infrastructure/
│   ├── docker/                 # Dockerfiles
│   ├── caddy/                  # Reverse proxy config
│   ├── prometheus/             # Prometheus config
│   ├── grafana/                # Grafana dashboards
│   ├── opentelemetry/          # OTel collector config
│   └── deployment/             # AWS deployment scripts
├── tests/
│   ├── integration/            # Cross-service integration tests
│   ├── contract/               # API and event contract tests
│   └── e2e/                    # Playwright E2E tests
├── docs/
│   ├── requirements.md         # Product requirements
│   ├── architecture.md         # System architecture
│   ├── microservices.md        # Microservices design
│   ├── database-design.md      # Database schemas
│   ├── api-documentation.md    # API reference
│   ├── authentication-security.md
│   ├── monitoring.md
│   ├── testing.md
│   ├── ci-cd.md
│   ├── deployment.md
│   ├── power-platform-setup.md
│   └── agile-workflow.md
├── .github/
│   ├── workflows/
│   │   ├── ci-backend.yml
│   │   ├── ci-frontend.yml
│   │   ├── integration-tests.yml
│   │   └── deploy.yml
│   ├── ISSUE_TEMPLATE/
│   └── pull_request_template.md
├── docker-compose.yml
├── .env.example
├── README.md
└── IMPLEMENTATION_STATUS.md
```

---

## Contributing

### Branching Strategy

- `main` - Production-ready code
- `develop` - Integration branch for features
- `feature/*` - Feature branches
- `bugfix/*` - Bug fix branches
- `release/*` - Release preparation branches

### Commit Convention

We follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add expense reimbursement approval flow
fix: prevent duplicate approval events
docs: update API documentation
test: add contract tests for notification service
refactor: extract approval policy evaluation to service
chore: update dependencies
```

### Pull Request Process

1. Create feature branch from `develop`
2. Implement feature with tests
3. Ensure all tests pass locally
4. Update documentation if needed
5. Create PR with description and acceptance criteria
6. Address review comments
7. Squash and merge when approved

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Documentation

- [Product Requirements](docs/requirements.md)
- [System Architecture](docs/architecture.md)
- [Microservices Design](docs/microservices.md)
- [Database Design](docs/database-design.md)
- [API Documentation](docs/api-documentation.md)
- [Authentication & Security](docs/authentication-security.md)
- [Monitoring & Observability](docs/monitoring.md)
- [Testing Strategy](docs/testing.md)
- [CI/CD Pipeline](docs/ci-cd.md)
- [Deployment Guide](docs/deployment.md)
- [Power Platform Setup](docs/power-platform-setup.md)
- [Agile Workflow](docs/agile-workflow.md)

---

## Support

For questions, issues, or contributions:

- **Issues**: https://github.com/username/flowdesk/issues
- **Discussions**: https://github.com/username/flowdesk/discussions
- **Email**: support@flowdesk.demo

---

## Acknowledgments

Built with modern technologies and best practices to demonstrate enterprise software engineering capabilities.

**Portfolio Project by [Your Name]**

Demonstrating:
- Microservices architecture
- Event-driven design
- Microsoft Power Platform integration
- Enterprise security patterns
- Production-grade monitoring
- Comprehensive testing
- Cloud deployment
- DevOps practices
