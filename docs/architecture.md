# FlowDesk - System Architecture

**Version:** 1.0  
**Last Updated:** January 2027  
**Status:** Phase 1 - Architecture Design

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [System Context](#system-context)
3. [Component Architecture](#component-architecture)
4. [Data Architecture](#data-architecture)
5. [Integration Architecture](#integration-architecture)
6. [Security Architecture](#security-architecture)
7. [Deployment Architecture](#deployment-architecture)
8. [Technology Decisions](#technology-decisions)

---

## Architecture Overview

FlowDesk implements a microservices architecture with two independently deployable backend services, a React-based management dashboard, and Microsoft Power Platform integration for employee-facing interactions.

### Architecture Principles

1. **Service Independence**: Each service owns its data and exposes well-defined APIs
2. **Event-Driven Communication**: Services communicate asynchronously via events
3. **Security by Design**: Authentication and authorization at every layer
4. **Observability First**: Built-in monitoring, tracing, and logging
5. **Failure Resilience**: Graceful degradation and retry mechanisms
6. **Configuration Over Code**: Business rules configurable without deployment

### High-Level Architecture

```mermaid
graph TB
    subgraph "User Interfaces"
        PA[Power Apps<br/>Canvas App]
        RD[React<br/>Dashboard]
    end
    
    subgraph "Integration Layer"
        PAuto[Power Automate<br/>Flows]
        CC[Custom<br/>Connector]
    end
    
    subgraph "API Gateway / Reverse Proxy"
        Caddy[Caddy]
    end
    
    subgraph "Backend Services"
        WS[Workflow Service<br/>FastAPI]
        NS[Notification Service<br/>FastAPI]
        NW[Notification Worker<br/>Background Process]
    end
    
    subgraph "Data Persistence"
        WDB[(Workflow<br/>PostgreSQL)]
        NDB[(Notification<br/>PostgreSQL)]
    end
    
    subgraph "Message Broker"
        Redis[Redis Streams]
    end
    
    subgraph "Monitoring Stack"
        Prom[Prometheus]
        Graf[Grafana]
        Jaeger[Jaeger]
        OTel[OpenTelemetry<br/>Collector]
    end
    
    subgraph "External Services"
        EntraID[Microsoft<br/>Entra ID]
        Teams[Microsoft<br/>Teams]
        Email[Email<br/>Service]
    end
    
    PA -->|HTTP/JSON| CC
    CC -->|HTTP/JSON| PAuto
    PAuto -->|REST API| Caddy
    RD -->|REST API| Caddy
    
    Caddy --> WS
    Caddy --> NS
    
    WS --> WDB
    WS -->|Publish Events| Redis
    
    Redis -->|Consume Events| NW
    NW --> NS
    NS --> NDB
    
    NW -->|Send| Email
    NW -->|Send| Teams
    
    WS -->|Metrics| Prom
    NS -->|Metrics| Prom
    WS -->|Traces| OTel
    NS -->|Traces| OTel
    OTel --> Jaeger
    Prom --> Graf
    
    RD -->|OAuth 2.0| EntraID
    PAuto -->|OAuth 2.0| EntraID
```

---

## System Context

### Actors

1. **Employee**: Submits requests, tracks status
2. **Manager**: Approves/rejects department requests
3. **Finance**: Approves/rejects high-value requests
4. **Administrator**: Manages system configuration
5. **Power Automate**: Orchestrates approval workflows
6. **Background Workers**: Process async tasks

### External Systems

1. **Microsoft Entra ID**: Identity and authentication provider
2. **Microsoft Teams**: Notification delivery channel
3. **Email Service**: SMTP-based notification delivery
4. **AWS S3** (future): Document storage

### System Boundaries

**What FlowDesk Does:**
- Manage approval request lifecycle
- Enforce approval policies
- Track audit history
- Send notifications
- Provide analytics
- Integrate with Microsoft Power Platform

**What FlowDesk Does NOT Do:**
- Financial accounting (integrates with external systems)
- HR management (reads employee data, doesn't manage it)
- Procurement execution (approves purchases, doesn't execute them)
- Document management system (stores references, not full DMS)

---

## Component Architecture

### Microservices Design

FlowDesk implements two genuinely independent microservices:

#### Service A: Workflow Service

**Responsibilities:**
- User authentication and authorization
- Request CRUD operations
- Approval policy evaluation
- State machine enforcement
- Audit logging
- Analytics queries
- Event publishing (transactional outbox pattern)

**Technology Stack:**
- Python 3.11+
- FastAPI
- SQLAlchemy (ORM)
- Alembic (migrations)
- PostgreSQL 15+
- Pydantic (validation)
- Python-Jose (JWT)

**API Structure:**
```
/api/v1/auth/*
/api/v1/users/*
/api/v1/departments/*
/api/v1/requests/*
/api/v1/requests/{id}/approve
/api/v1/requests/{id}/reject
/api/v1/approvals/*
/api/v1/policies/*
/api/v1/analytics/*
/api/v1/audit-logs/*
/health
/ready
/metrics
```

**Database Ownership:**
- Full ownership of `workflow_db`
- No shared database access
- Event publishing for external communication

**Configuration:**
```env
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
JWT_SECRET_KEY=...
ENTRA_TENANT_ID=...
ENTRA_CLIENT_ID=...
```

#### Service B: Notification Service

**Responsibilities:**
- Event consumption from Redis Streams
- Notification template management
- Notification delivery coordination
- Retry logic and dead-letter handling
- Delivery status tracking
- Idempotent event processing

**Technology Stack:**
- Python 3.11+
- FastAPI (for status API)
- SQLAlchemy
- Alembic
- PostgreSQL 15+
- Redis Streams
- SMTP library (email)
- Microsoft Graph SDK (Teams)

**API Structure:**
```
/api/v1/notifications/*
/api/v1/notifications/{id}/status
/api/v1/notifications/{id}/retry
/health
/ready
/metrics
```

**Background Worker:**
- Separate Python process
- Consumes from Redis Streams
- Maintains consumer group position
- Implements exponential backoff
- Handles dead-letter events

**Database Ownership:**
- Full ownership of `notification_db`
- No access to `workflow_db`
- Receives all data via events

**Configuration:**
```env
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
SMTP_HOST=...
SMTP_PORT=...
TEAMS_WEBHOOK_URL=...
MS_GRAPH_CLIENT_ID=...
```

### Service Communication: Event-Driven Architecture

#### Why Events Over REST?

**Decision:** Use Redis Streams for service-to-service communication

**Rationale:**
1. **Decoupling**: Notification Service doesn't need to be online when request approved
2. **Resilience**: Events persist until successfully processed
3. **Scalability**: Multiple consumers can process different event types
4. **Auditability**: Event history maintained in stream
5. **Replay**: Can reprocess events if needed

**Alternative Considered:** Direct REST calls
- **Rejected because:** Creates tight coupling, failure cascade, difficult retry logic

#### Event Schema Design

**Event Structure:**
```json
{
  "event_id": "evt_123abc",
  "event_type": "request.approved",
  "event_version": "1.0",
  "timestamp": "2027-01-15T10:30:00Z",
  "correlation_id": "req_456def",
  "payload": {
    "request_id": "req_456def",
    "request_type": "purchase_request",
    "requester_id": "usr_789",
    "requester_email": "john.doe@company.com",
    "approver_id": "usr_101",
    "approver_name": "Jane Manager",
    "amount": 5000.00,
    "currency": "USD",
    "title": "New laptop for development"
  }
}
```

**Event Types:**
- `request.submitted` - New request created
- `request.approved` - Approval granted at any stage
- `request.rejected` - Request rejected
- `request.escalated` - Overdue approval escalated
- `request.cancelled` - Request cancelled by requester
- `approval.required` - New approval step needed
- `notification.requested` - Explicit notification trigger

#### Transactional Outbox Pattern

**Problem:** How to ensure events are published when database transaction commits?

**Solution:** Transactional Outbox Pattern

**Implementation:**
1. Write event to `outbox_events` table in same transaction as business logic
2. Background job reads from outbox table
3. Publishes to Redis Streams
4. Marks outbox record as published
5. Periodic cleanup of old published events

```python
# Pseudo-code
async def approve_request(request_id: str, approver_id: str):
    async with db.transaction():
        # 1. Update request state
        request.state = "APPROVED"
        db.add(request)
        
        # 2. Create audit log
        audit = AuditLog(action="APPROVE", ...)
        db.add(audit)
        
        # 3. Write to outbox (same transaction!)
        event = OutboxEvent(
            event_type="request.approved",
            payload={...}
        )
        db.add(event)
        
        await db.commit()
    
    # Transaction committed - event guaranteed in DB
    # Background worker will publish to Redis
```

#### Idempotent Event Processing

**Problem:** What if same event processed twice?

**Solution:** Idempotency keys

**Implementation:**
```python
async def process_event(event: Event):
    # Check if already processed
    existing = await db.query(ProcessedEvent).filter_by(
        event_id=event.event_id
    ).first()
    
    if existing:
        logger.info(f"Event {event.event_id} already processed, skipping")
        return
    
    # Process event
    await send_notification(event.payload)
    
    # Mark as processed (same transaction as notification record)
    async with db.transaction():
        processed = ProcessedEvent(
            event_id=event.event_id,
            processed_at=datetime.utcnow()
        )
        db.add(processed)
        await db.commit()
```

### Frontend Architecture

#### React Management Dashboard

**Structure:**
```
frontend/
├── src/
│   ├── api/              # API client and types
│   ├── components/       # Reusable UI components
│   │   ├── common/       # Buttons, inputs, modals
│   │   ├── layout/       # Header, sidebar, footer
│   │   └── requests/     # Request-specific components
│   ├── pages/            # Route-level components
│   │   ├── Login.tsx
│   │   ├── Dashboard.tsx
│   │   ├── Approvals.tsx
│   │   ├── RequestDetail.tsx
│   │   ├── Analytics.tsx
│   │   └── Admin/
│   ├── hooks/            # Custom React hooks
│   ├── context/          # React context (auth, etc.)
│   ├── utils/            # Utility functions
│   ├── types/            # TypeScript types
│   └── App.tsx
├── tests/
│   ├── unit/
│   └── integration/
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

**Key Patterns:**
- Protected routes with auth context
- React Query for data fetching and caching
- Centralized API client with interceptors
- TypeScript for type safety
- Component composition over inheritance
- Custom hooks for business logic reuse

**State Management:**
```typescript
// Auth context
const AuthContext = React.createContext<AuthContextType | null>(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  
  // Login, logout, token refresh logic
  
  return (
    <AuthContext.Provider value={{ user, token, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

// Protected route
function ProtectedRoute({ children, requiredRole }) {
  const { user, token } = useAuth();
  
  if (!token) return <Navigate to="/login" />;
  if (requiredRole && user.role !== requiredRole) {
    return <Navigate to="/unauthorized" />;
  }
  
  return children;
}
```

#### Power Apps Canvas App

**Screen Structure:**
1. **Home Screen**: Quick actions, pending requests summary
2. **New Purchase Request Screen**: Form with validation
3. **New Reimbursement Screen**: Form with receipt upload
4. **New Access Request Screen**: Form with resource selection
5. **My Requests Screen**: Filtered gallery, search
6. **Request Detail Screen**: Full details, status timeline

**Data Flow:**
```
Power Apps → Custom Connector → Caddy → Workflow Service
                ↓
         Power Automate Flow
                ↓
         Approvals Connector
                ↓
         Manager/Finance
                ↓
         Approval Decision
                ↓
    Update via Custom Connector
```

**Power Fx Patterns:**
```
// Form validation
If(
    IsBlank(TitleInput.Text) || 
    AmountInput.Value <= 0 || 
    IsBlank(JustificationInput.Text),
    Notify("Please fill all required fields", NotificationType.Error),
    // Submit request
    Set(submitResult, CustomConnector.CreatePurchaseRequest({
        title: TitleInput.Text,
        amount: AmountInput.Value,
        justification: JustificationInput.Text
    }));
    If(
        !IsBlank(submitResult.id),
        Navigate(RequestDetailScreen, ScreenTransition.Fade),
        Notify("Failed to submit request", NotificationType.Error)
    )
)
```

### Power Automate Flows

#### Flow Architecture Pattern

**All flows follow this pattern:**
1. **Trigger**: HTTP request from Power Apps or scheduled trigger
2. **Validation**: Verify required fields present
3. **API Call**: Create/update request via custom connector
4. **Error Handling**: Catch API errors, notify user
5. **Approval**: Use Approvals connector for human decision
6. **API Update**: Send decision back to Workflow Service
7. **Notification**: Notify requester of outcome

**Example: Purchase Request Flow**
```
Trigger: When HTTP request received
  ↓
Parse JSON (request body)
  ↓
Condition: Validate required fields
  ├─ If valid:
  │   ↓
  │  HTTP: POST /api/v1/requests/purchase
  │   ↓
  │  Parse JSON (response)
  │   ↓
  │  Condition: Check if approval required
  │   ├─ If manager approval needed:
  │   │   ↓
  │   │  Start and wait for approval (Manager)
  │   │   ↓
  │   │  Condition: Check manager decision
  │   │   ├─ If approved:
  │   │   │   ↓
  │   │   │  HTTP: POST /api/v1/requests/{id}/approve
  │   │   │   ↓
  │   │   │  Condition: Check if Finance approval needed
  │   │   │   ├─ If yes: Start Finance approval flow
  │   │   │   └─ If no: Send success notification
  │   │   └─ If rejected:
  │   │       ↓
  │   │      HTTP: POST /api/v1/requests/{id}/reject
  │   │       ↓
  │   │      Send rejection notification
  │   └─ If no approval required:
  │       ↓
  │      HTTP: POST /api/v1/requests/{id}/auto-approve
  └─ If invalid:
      ↓
     Return error response
```

---

## Data Architecture

### Database Design Principles

1. **Service Data Ownership**: Each service owns its database completely
2. **Normalized Schema**: Third normal form where appropriate
3. **Referential Integrity**: Foreign keys with appropriate cascade rules
4. **Audit Trail**: Created/updated timestamps on all tables
5. **Soft Deletes**: Logical deletes for important records
6. **Indexing Strategy**: Indexes on foreign keys and common query patterns

### Workflow Service Database Schema

#### Core Tables

**users**
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    username VARCHAR(100) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    password_hash VARCHAR(255),  -- NULL for OAuth-only users
    department_id UUID REFERENCES departments(id),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_department_id ON users(department_id);
```

**departments**
```sql
CREATE TABLE departments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(255) UNIQUE NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    manager_id UUID REFERENCES users(id),
    budget_limit DECIMAL(15, 2),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**role_assignments**
```sql
CREATE TABLE role_assignments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(50) NOT NULL,  -- EMPLOYEE, MANAGER, FINANCE, ADMIN
    department_id UUID REFERENCES departments(id),  -- NULL for global roles
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(user_id, role, department_id)
);

CREATE INDEX idx_role_assignments_user_id ON role_assignments(user_id);
```

**requests**
```sql
CREATE TABLE requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    request_number VARCHAR(50) UNIQUE NOT NULL,  -- REQ-2027-0001
    request_type VARCHAR(50) NOT NULL,  -- PURCHASE, REIMBURSEMENT, ACCESS
    title VARCHAR(200) NOT NULL,
    requester_id UUID REFERENCES users(id),
    department_id UUID REFERENCES departments(id),
    state VARCHAR(50) NOT NULL,  -- DRAFT, SUBMITTED, PENDING_MANAGER, etc.
    priority VARCHAR(20) DEFAULT 'NORMAL',  -- LOW, NORMAL, HIGH, URGENT
    submitted_at TIMESTAMP,
    completed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    version INTEGER DEFAULT 1  -- For optimistic locking
);

CREATE INDEX idx_requests_requester_id ON requests(requester_id);
CREATE INDEX idx_requests_department_id ON requests(department_id);
CREATE INDEX idx_requests_state ON requests(state);
CREATE INDEX idx_requests_submitted_at ON requests(submitted_at);
```

**purchase_request_details**
```sql
CREATE TABLE purchase_request_details (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    request_id UUID REFERENCES requests(id) ON DELETE CASCADE,
    description TEXT NOT NULL,
    amount DECIMAL(15, 2) NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) DEFAULT 'USD',
    justification TEXT NOT NULL,
    required_date DATE NOT NULL,
    document_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_purchase_details_request_id ON purchase_request_details(request_id);
```

**reimbursement_details**
```sql
CREATE TABLE reimbursement_details (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    request_id UUID REFERENCES requests(id) ON DELETE CASCADE,
    category VARCHAR(50) NOT NULL,  -- TRAVEL, MEALS, SUPPLIES, etc.
    amount DECIMAL(15, 2) NOT NULL CHECK (amount > 0),
    currency VARCHAR(3) DEFAULT 'USD',
    expense_date DATE NOT NULL,
    description TEXT NOT NULL,
    justification TEXT NOT NULL,
    receipt_url VARCHAR(500) NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_reimbursement_details_request_id ON reimbursement_details(request_id);
```

**access_request_details**
```sql
CREATE TABLE access_request_details (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    request_id UUID REFERENCES requests(id) ON DELETE CASCADE,
    resource_type VARCHAR(50) NOT NULL,
    resource_name VARCHAR(200) NOT NULL,
    access_level VARCHAR(50) NOT NULL,  -- READ, WRITE, ADMIN
    justification TEXT NOT NULL,
    required_date DATE NOT NULL,
    duration VARCHAR(50) NOT NULL,  -- TEMPORARY_30, TEMPORARY_90, PERMANENT
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_access_details_request_id ON access_request_details(request_id);
```

**approval_policies**
```sql
CREATE TABLE approval_policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    policy_name VARCHAR(100) UNIQUE NOT NULL,
    request_type VARCHAR(50) NOT NULL,
    conditions JSONB NOT NULL,  -- e.g., {"min_amount": 0, "max_amount": 1000}
    required_approvers JSONB NOT NULL,  -- e.g., ["MANAGER", "FINANCE"]
    escalation_hours INTEGER DEFAULT 48,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_approval_policies_request_type ON approval_policies(request_type);
```

**approval_steps**
```sql
CREATE TABLE approval_steps (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    request_id UUID REFERENCES requests(id) ON DELETE CASCADE,
    step_number INTEGER NOT NULL,
    approver_role VARCHAR(50) NOT NULL,
    approver_id UUID REFERENCES users(id),
    state VARCHAR(50) NOT NULL,  -- PENDING, APPROVED, REJECTED, SKIPPED
    decision_at TIMESTAMP,
    decision_reason TEXT,
    created_at TIMESTAMP DEFAULT NOW(),
    UNIQUE(request_id, step_number)
);

CREATE INDEX idx_approval_steps_request_id ON approval_steps(request_id);
CREATE INDEX idx_approval_steps_approver_id ON approval_steps(approver_id);
CREATE INDEX idx_approval_steps_state ON approval_steps(state);
```

**audit_logs**
```sql
CREATE TABLE audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    timestamp TIMESTAMP DEFAULT NOW(),
    user_id UUID REFERENCES users(id),
    action_type VARCHAR(100) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id UUID,
    old_state JSONB,
    new_state JSONB,
    ip_address VARCHAR(45),
    user_agent TEXT,
    result VARCHAR(20) NOT NULL,  -- SUCCESS, FAILURE
    failure_reason TEXT,
    correlation_id UUID
);

CREATE INDEX idx_audit_logs_timestamp ON audit_logs(timestamp);
CREATE INDEX idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX idx_audit_logs_resource_type_id ON audit_logs(resource_type, resource_id);
CREATE INDEX idx_audit_logs_correlation_id ON audit_logs(correlation_id);
```

**outbox_events**
```sql
CREATE TABLE outbox_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id VARCHAR(100) UNIQUE NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    event_version VARCHAR(10) DEFAULT '1.0',
    correlation_id UUID,
    payload JSONB NOT NULL,
    published BOOLEAN DEFAULT FALSE,
    published_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_outbox_events_published ON outbox_events(published, created_at);
CREATE INDEX idx_outbox_events_correlation_id ON outbox_events(correlation_id);
```

**idempotency_records**
```sql
CREATE TABLE idempotency_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    idempotency_key VARCHAR(255) UNIQUE NOT NULL,
    request_path VARCHAR(500) NOT NULL,
    request_method VARCHAR(10) NOT NULL,
    response_status INTEGER,
    response_body JSONB,
    created_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL
);

CREATE INDEX idx_idempotency_key ON idempotency_records(idempotency_key);
CREATE INDEX idx_idempotency_expires_at ON idempotency_records(expires_at);
```

### Notification Service Database Schema

**notification_events**
```sql
CREATE TABLE notification_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id VARCHAR(100) UNIQUE NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    correlation_id UUID,
    payload JSONB NOT NULL,
    processed BOOLEAN DEFAULT FALSE,
    processed_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_notification_events_processed ON notification_events(processed, created_at);
CREATE INDEX idx_notification_events_event_id ON notification_events(event_id);
```

**notification_templates**
```sql
CREATE TABLE notification_templates (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    template_name VARCHAR(100) UNIQUE NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    channel VARCHAR(50) NOT NULL,  -- EMAIL, TEAMS
    subject_template TEXT,
    body_template TEXT NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_notification_templates_event_type ON notification_templates(event_type);
```

**notification_deliveries**
```sql
CREATE TABLE notification_deliveries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    notification_event_id UUID REFERENCES notification_events(id),
    recipient_email VARCHAR(255) NOT NULL,
    channel VARCHAR(50) NOT NULL,
    subject VARCHAR(500),
    body TEXT,
    status VARCHAR(50) NOT NULL,  -- PENDING, SENT, FAILED, RETRY
    attempts INTEGER DEFAULT 0,
    max_attempts INTEGER DEFAULT 5,
    next_retry_at TIMESTAMP,
    sent_at TIMESTAMP,
    failed_at TIMESTAMP,
    failure_reason TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_notification_deliveries_status ON notification_deliveries(status);
CREATE INDEX idx_notification_deliveries_next_retry ON notification_deliveries(next_retry_at) WHERE status = 'RETRY';
```

### Entity Relationships

```mermaid
erDiagram
    users ||--o{ requests : creates
    users ||--o{ approval_steps : approves
    users ||--o{ audit_logs : performs
    departments ||--o{ users : contains
    departments ||--o{ requests : owns
    requests ||--o| purchase_request_details : has
    requests ||--o| reimbursement_details : has
    requests ||--o| access_request_details : has
    requests ||--o{ approval_steps : requires
    requests ||--o{ audit_logs : tracks
```

---

## Integration Architecture

### Microsoft Power Platform Integration

#### Custom Connector

**Purpose:** Expose FlowDesk APIs to Power Platform components

**Authentication:**
- OAuth 2.0 (Microsoft Entra ID) for production
- API Key for development/testing

**Connector Definition:**
```json
{
  "swagger": "2.0",
  "info": {
    "title": "FlowDesk Workflow API",
    "description": "Enterprise workflow and approval automation",
    "version": "1.0"
  },
  "host": "api.flowdesk.company.com",
  "basePath": "/api/v1",
  "schemes": ["https"],
  "securityDefinitions": {
    "oauth2": {
      "type": "oauth2",
      "flow": "accessCode",
      "authorizationUrl": "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/authorize",
      "tokenUrl": "https://login.microsoftonline.com/{tenant}/oauth2/v2.0/token",
      "scopes": {
        "api://flowdesk/.default": "Access FlowDesk API"
      }
    }
  }
}
```

**Exposed Operations:**
- `CreatePurchaseRequest`
- `CreateReimbursementRequest`
- `CreateAccessRequest`
- `GetMyRequests`
- `GetRequestById`
- `ApproveRequest`
- `RejectRequest`

#### Integration Patterns

**Pattern 1: Power Apps → Custom Connector → Workflow Service**
```
Power Apps Form
  → OnSelect: CustomConnector.CreatePurchaseRequest()
    → POST /api/v1/requests/purchase
      → Workflow Service validates and creates
        → Returns request_id
          → Power Apps navigates to detail screen
```

**Pattern 2: Power Automate → Approvals → Custom Connector**
```
Power Apps triggers flow
  → Power Automate receives HTTP request
    → Creates request via Custom Connector
      → Waits for response with request_id
        → Starts Approvals connector
          → Manager receives approval in Teams/Email
            → Manager approves/rejects
              → Power Automate sends decision via Custom Connector
                → Workflow Service updates state
                  → Publishes event to Redis
                    → Notification Service sends confirmation
```

### Authentication Flow

```mermaid
sequenceDiagram
    participant User
    participant PowerApp
    participant EntraID
    participant CustomConn
    participant WorkflowSvc
    
    User->>PowerApp: Launch app
    PowerApp->>EntraID: Initiate OAuth flow
    EntraID->>User: Login prompt
    User->>EntraID: Credentials
    EntraID->>PowerApp: Access token
    PowerApp->>CustomConn: API call with token
    CustomConn->>WorkflowSvc: Forward request + token
    WorkflowSvc->>EntraID: Validate token
    EntraID->>WorkflowSvc: Token valid
    WorkflowSvc->>CustomConn: Response
    CustomConn->>PowerApp: Response
    PowerApp->>User: Display result
```

---

## Security Architecture

### Defense in Depth

**Layer 1: Network Security**
- TLS 1.3 for all external traffic
- Internal service network isolation
- Firewall rules (only required ports open)
- DDoS protection (cloud provider)

**Layer 2: Authentication**
- Microsoft Entra ID for primary authentication
- JWT tokens with 1-hour expiry
- Refresh token rotation
- Multi-factor authentication (Entra ID configured)

**Layer 3: Authorization**
- Role-based access control (RBAC)
- Department-level isolation
- Resource-level permission checks
- Principle of least privilege

**Layer 4: Application Security**
- Input validation (Pydantic models)
- Output encoding
- SQL injection prevention (ORM)
- XSS prevention (React escaping)
- CSRF protection (token-based)
- Rate limiting (per-user, per-endpoint)

**Layer 5: Data Security**
- Encrypted connections (TLS)
- Encrypted storage (PostgreSQL encryption at rest)
- Secrets in environment variables
- No sensitive data in logs
- Audit logging

### Security Verification Tests

```python
# Test: Employee cannot access other employee's request
async def test_cross_employee_access():
    employee1_token = create_token(user_id="emp1")
    employee2_request_id = "req_emp2_001"
    
    response = await client.get(
        f"/api/v1/requests/{employee2_request_id}",
        headers={"Authorization": f"Bearer {employee1_token}"}
    )
    
    assert response.status_code == 403
    assert "not authorized" in response.json()["detail"]

# Test: Manager cannot approve outside department
async def test_cross_department_approval():
    manager_token = create_token(user_id="mgr1", department="Engineering")
    sales_request_id = "req_sales_001"
    
    response = await client.post(
        f"/api/v1/requests/{sales_request_id}/approve",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    
    assert response.status_code == 403

# Test: Duplicate approval prevention
async def test_duplicate_approval():
    manager_token = create_token(user_id="mgr1")
    request_id = "req_001"
    
    # First approval
    response1 = await client.post(
        f"/api/v1/requests/{request_id}/approve",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    assert response1.status_code == 200
    
    # Attempt duplicate
    response2 = await client.post(
        f"/api/v1/requests/{request_id}/approve",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    assert response2.status_code == 409  # Conflict
```

---

## Deployment Architecture

### Local Development (Docker Compose)

```yaml
services:
  caddy:
    image: caddy:2
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./infrastructure/caddy/Caddyfile:/etc/caddy/Caddyfile
  
  workflow-service:
    build: ./services/workflow-service
    environment:
      - DATABASE_URL=postgresql://workflow:password@workflow-db:5432/workflow_db
      - REDIS_URL=redis://redis:6379
    depends_on:
      - workflow-db
      - redis
  
  notification-service:
    build: ./services/notification-service
    environment:
      - DATABASE_URL=postgresql://notification:password@notification-db:5432/notification_db
      - REDIS_URL=redis://redis:6379
    depends_on:
      - notification-db
      - redis
  
  notification-worker:
    build: ./workers/notification-worker
    environment:
      - DATABASE_URL=postgresql://notification:password@notification-db:5432/notification_db
      - REDIS_URL=redis://redis:6379
    depends_on:
      - notification-db
      - redis
  
  frontend:
    build: ./frontend
    environment:
      - VITE_API_BASE_URL=http://localhost/api
  
  workflow-db:
    image: postgres:15
    environment:
      - POSTGRES_USER=workflow
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=workflow_db
    volumes:
      - workflow-db-data:/var/lib/postgresql/data
  
  notification-db:
    image: postgres:15
    environment:
      - POSTGRES_USER=notification
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=notification_db
    volumes:
      - notification-db-data:/var/lib/postgresql/data
  
  redis:
    image: redis:7
    volumes:
      - redis-data:/data
  
  prometheus:
    image: prom/prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./infrastructure/prometheus/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
  
  grafana:
    image: grafana/grafana
    ports:
      - "3000:3000"
    volumes:
      - ./infrastructure/grafana/provisioning:/etc/grafana/provisioning
      - grafana-data:/var/lib/grafana
  
  jaeger:
    image: jaegertracing/all-in-one:latest
    ports:
      - "16686:16686"
      - "4318:4318"
  
  otel-collector:
    image: otel/opentelemetry-collector:latest
    volumes:
      - ./infrastructure/opentelemetry/otel-collector-config.yml:/etc/otel-collector-config.yml
    command: ["--config=/etc/otel-collector-config.yml"]

volumes:
  workflow-db-data:
  notification-db-data:
  redis-data:
  prometheus-data:
  grafana-data:
```

### AWS Deployment Architecture

```mermaid
graph TB
    subgraph "AWS Cloud"
        subgraph "VPC"
            subgraph "Public Subnets"
                ALB[Application Load Balancer]
            end
            
            subgraph "Private Subnets"
                EC2_1[EC2 Instance 1<br/>Docker Compose]
                EC2_2[EC2 Instance 2<br/>Docker Compose]
            end
            
            subgraph "Database Subnets"
                RDS_WF[(RDS PostgreSQL<br/>Workflow DB)]
                RDS_NOT[(RDS PostgreSQL<br/>Notification DB)]
                ElastiCache[ElastiCache<br/>Redis]
            end
        end
        
        S3[S3 Bucket<br/>Document Storage]
        CloudWatch[CloudWatch<br/>Logs & Metrics]
        Secrets[Secrets Manager]
    end
    
    Internet[Internet] --> ALB
    ALB --> EC2_1
    ALB --> EC2_2
    EC2_1 --> RDS_WF
    EC2_1 --> RDS_NOT
    EC2_1 --> ElastiCache
    EC2_1 --> S3
    EC2_2 --> RDS_WF
    EC2_2 --> RDS_NOT
    EC2_2 --> ElastiCache
    EC2_2 --> S3
    EC2_1 --> CloudWatch
    EC2_2 --> CloudWatch
    EC2_1 --> Secrets
    EC2_2 --> Secrets
```

**Deployment Steps:**
1. Provision VPC with public/private subnets
2. Create RDS PostgreSQL instances (Multi-AZ)
3. Create ElastiCache Redis cluster
4. Create S3 bucket for documents
5. Create EC2 instances in Auto Scaling Group
6. Deploy Docker Compose stack to EC2
7. Configure Application Load Balancer
8. Set up CloudWatch alarms
9. Configure Route 53 DNS

---

## Technology Decisions

### Why FastAPI?
**Decision:** Use FastAPI for backend services

**Rationale:**
- Native async/await support (high concurrency)
- Automatic OpenAPI documentation
- Pydantic validation (type safety)
- Fast performance (comparable to Node.js, Go)
- Modern Python features
- Large ecosystem

**Alternatives Considered:**
- Django REST Framework: Too heavy, sync-first
- Flask: Lacks built-in validation and docs
- Node.js/Express: Adds another language

### Why PostgreSQL?
**Decision:** PostgreSQL for primary data storage

**Rationale:**
- ACID compliance (critical for financial data)
- Rich data types (JSONB for flexible data)
- Excellent performance with proper indexing
- Strong ecosystem and tooling
- Native UUID support
- Common table expressions and window functions

**Alternatives Considered:**
- MySQL: Less feature-rich, weaker JSON support
- MongoDB: Not suitable for relational data and transactions

### Why Redis Streams?
**Decision:** Redis Streams for event messaging

**Rationale:**
- Persistent message queue
- Consumer groups (multiple workers)
- Acknowledgment mechanism
- Replay capability
- Lower operational complexity than Kafka
- In-memory speed

**Alternatives Considered:**
- RabbitMQ: More complex setup
- Kafka: Overkill for this scale
- SQS: Vendor lock-in, eventual consistency issues

### Why React (not Angular/Vue)?
**Decision:** React for frontend

**Rationale:**
- Large ecosystem and community
- Excellent TypeScript support
- Component composition model
- React Query for data fetching
- Wide industry adoption (resume value)

**Alternatives Considered:**
- Angular: Steeper learning curve, more opinionated
- Vue: Smaller ecosystem, less enterprise adoption

### Why Microservices (not monolith)?
**Decision:** Two-service microservices architecture

**Rationale:**
- Demonstrate understanding of distributed systems
- Independent deployment and scaling
- Technology diversity capability
- Failure isolation
- Aligns with job requirements

**Tradeoffs Accepted:**
- Increased complexity
- Network latency between services
- Distributed transactions complexity
- More operational overhead

**Why Not More Services:**
- Two services sufficient to demonstrate pattern
- Avoid over-engineering
- Keep operational complexity manageable
- Focus on quality over quantity

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | January 2027 | System Architect | Initial architecture document |

---

**Document Status:** ✅ **Approved for Implementation**
