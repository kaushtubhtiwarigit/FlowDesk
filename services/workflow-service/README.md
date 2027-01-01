# FlowDesk Workflow Service

Enterprise workflow request management and approval orchestration service.

## Features

- Request lifecycle management (Purchase, Reimbursement, Access)
- Multi-stage approval workflows
- Configurable approval policies
- JWT authentication
- Role-based authorization (RBAC)
- Complete audit logging
- Event publishing (transactional outbox)
- PostgreSQL database with async SQLAlchemy
- OpenAPI documentation
- Prometheus metrics
- Health and readiness endpoints

## Quick Start

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements-dev.txt

# Set up environment variables
cp ../../.env.example ../../.env
# Edit .env with your configuration

# Run database migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --port 8000
```

### Docker

```bash
# Build image
docker build -t flowdesk-workflow:latest .

# Run container
docker run -p 8000:8000 flowdesk-workflow:latest
```

### Docker Compose (Recommended)

```bash
# From project root
docker-compose up -d
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/api/v1/docs
- **ReDoc**: http://localhost:8000/api/v1/redoc
- **OpenAPI JSON**: http://localhost:8000/api/v1/openapi.json

## Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_main.py

# Run unit tests only
pytest -m unit

# Run integration tests only
pytest -m integration
```

## Database Migrations

```bash
# Create new migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback one migration
alembic downgrade -1

# Show current revision
alembic current

# Show migration history
alembic history
```

## Project Structure

```
app/
├── api/            # API endpoints
├── core/           # Configuration and security
├── db/             # Database connection
├── models/         # SQLAlchemy models
├── schemas/        # Pydantic schemas
├── services/       # Business logic
└── main.py         # FastAPI application
alembic/            # Database migrations
tests/              # Test suite
```

## Environment Variables

See `.env.example` for complete list. Key variables:

- `WORKFLOW_DATABASE_URL` - PostgreSQL connection string
- `WORKFLOW_REDIS_URL` - Redis connection string
- `WORKFLOW_JWT_SECRET_KEY` - JWT signing key
- `WORKFLOW_API_PORT` - API port (default: 8000)

## Health Endpoints

- `GET /health` - Basic health check
- `GET /ready` - Readiness check (includes DB connectivity)
- `GET /metrics` - Prometheus metrics

## Architecture

This service:
- Owns the `workflow_db` PostgreSQL database
- Publishes events to Redis Streams
- Does NOT directly access other service databases
- Communicates asynchronously via events

## Security

- JWT-based authentication
- Role-based authorization (Employee, Manager, Finance, Admin)
- Department-level access isolation
- Input validation via Pydantic
- Password hashing with bcrypt
- Audit logging for all operations

## Dependencies

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- FastAPI
- SQLAlchemy (async)
- Alembic

## License

MIT License - See LICENSE file in project root
