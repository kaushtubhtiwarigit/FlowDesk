# FlowDesk - Microservices Design

**Version:** 1.0  
**Last Updated:** January 2027  
**Status:** Phase 1 - Design Complete

---

## Table of Contents

1. [Microservices Principles](#microservices-principles)
2. [Service Boundaries](#service-boundaries)
3. [Service Communication](#service-communication)
4. [Data Ownership](#data-ownership)
5. [Service Contracts](#service-contracts)
6. [Failure Handling](#failure-handling)
7. [Independent Deployment](#independent-deployment)

---

## Microservices Principles

### What Makes This True Microservices

FlowDesk implements **genuine microservices**, not just a modular monolith split into folders. Each service:

✅ **Has its own database** - No shared database access  
✅ **Can be deployed independently** - Separate Docker images, separate deployment  
✅ **Communicates via well-defined APIs/events** - No direct function calls  
✅ **Can be developed in different technologies** - (Though we use Python for both)  
✅ **Can scale independently** - Different resource requirements  
✅ **Can fail independently** - One service down doesn't kill the other  
✅ **Has its own CI/CD pipeline** - Separate testing and deployment  

### Why Two Services (Not One, Not Ten)?

**One Service (Monolith):**
- ❌ Doesn't demonstrate distributed systems understanding
- ❌ Can't show service communication patterns
- ❌ Misses microservices on resume

**Ten Services:**
- ❌ Over-engineered for the problem domain
- ❌ Operational complexity overwhelms learning value
- ❌ Cannot maintain quality across all services

**Two Services (FlowDesk Choice):**
- ✅ Demonstrates microservices architecture
- ✅ Shows service boundaries and communication
- ✅ Manageable operational complexity
- ✅ Clear separation of concerns
- ✅ Can explain design decisions in interviews

---

## Service Boundaries

### Service A: Workflow Service

#### Business Capability
"Manage approval request lifecycle from creation to completion"

#### Responsibilities
- **Request Management**: CRUD operations for purchase, reimbursement, and access requests
- **Approval Orchestration**: Determine approval chain, track approval steps
- **Policy Enforcement**: Evaluate and enforce approval policies
- **State Management**: Maintain request state machine, prevent invalid transitions
- **Authorization**: User and role management, permission checks
- **Audit Logging**: Record all state changes and decisions
- **Analytics**: Provide business intelligence queries
- **Event Publishing**: Publish domain events to message broker

#### What It Does NOT Do
- ❌ Send emails or Teams messages (delegates to Notification Service)
- ❌ Store notification templates (Notification Service owns these)
- ❌ Track notification delivery status
- ❌ Retry failed notifications

#### API Surface
```
Authentication & Users:
  POST   /api/v1/auth/login
  POST   /api/v1/auth/refresh
  GET    /api/v1/users/me
  GET    /api/v1/users/{id}
  PATCH  /api/v1/users/{id}

Departments:
  GET    /api/v1/departments
  POST   /api/v1/departments
  GET    /api/v1/departments/{id}
  PATCH  /api/v1/departments/{id}

Requests:
  POST   /api/v1/requests/purchase
  POST   /api/v1/requests/reimbursement
  POST   /api/v1/requests/access
  GET    /api/v1/requests
  GET    /api/v1/requests/{id}
  PATCH  /api/v1/requests/{id}
  DELETE /api/v1/requests/{id}
  
  POST   /api/v1/requests/{id}/submit
  POST   /api/v1/requests/{id}/approve
  POST   /api/v1/requests/{id}/reject
  POST   /api/v1/requests/{id}/cancel

Approvals:
  GET    /api/v1/approvals/pending
  GET    /api/v1/approvals/overdue
  GET    /api/v1/approvals/history/{request_id}

Policies:
  GET    /api/v1/policies
  POST   /api/v1/policies
  GET    /api/v1/policies/{id}
  PATCH  /api/v1/policies/{id}

Analytics:
  GET    /api/v1/analytics/dashboard
  GET    /api/v1/analytics/spending
  GET    /api/v1/analytics/approval-metrics

Audit:
  GET    /api/v1/audit-logs
  GET    /api/v1/audit-logs/{id}

Health:
  GET    /health
  GET    /ready
  GET    /metrics
```

#### Database Tables Owned
- `users`
- `departments`
- `role_assignments`
- `requests`
- `purchase_request_details`
- `reimbursement_details`
- `access_request_details`
- `approval_policies`
- `approval_steps`
- `audit_logs`
- `outbox_events`
- `idempotency_records`

#### Events Published
```python
# When request submitted
{
    "event_type": "request.submitted",
    "payload": {
        "request_id": "req_123",
        "request_type": "purchase_request",
        "requester_email": "john@company.com",
        "amount": 5000,
        "title": "New laptop"
    }
}

# When approval required
{
    "event_type": "approval.required",
    "payload": {
        "request_id": "req_123",
        "approver_role": "MANAGER",
        "approver_email": "manager@company.com",
        "deadline": "2027-01-20T17:00:00Z"
    }
}

# When request approved
{
    "event_type": "request.approved",
    "payload": {
        "request_id": "req_123",
        "approver_name": "Jane Manager",
        "requester_email": "john@company.com",
        "next_step": "PENDING_FINANCE"
    }
}

# When request rejected
{
    "event_type": "request.rejected",
    "payload": {
        "request_id": "req_123",
        "approver_name": "Jane Manager",
        "requester_email": "john@company.com",
        "reason": "Budget not available this quarter"
    }
}

# When approval overdue
{
    "event_type": "approval.escalated",
    "payload": {
        "request_id": "req_123",
        "original_approver_email": "manager@company.com",
        "escalation_target_email": "director@company.com",
        "overdue_days": 3
    }
}
```

#### Configuration
```env
# Database
DATABASE_URL=postgresql://user:pass@host:5432/workflow_db
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=10

# Redis
REDIS_URL=redis://host:6379
REDIS_STREAM_NAME=flowdesk_events

# Authentication
JWT_SECRET_KEY=<secret>
JWT_ALGORITHM=HS256
JWT_EXPIRY_MINUTES=60
ENTRA_TENANT_ID=<tenant>
ENTRA_CLIENT_ID=<client_id>
ENTRA_CLIENT_SECRET=<secret>

# Application
ENVIRONMENT=production
LOG_LEVEL=INFO
CORS_ORIGINS=https://app.flowdesk.com

# Monitoring
OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4318
PROMETHEUS_PORT=9090
```

---

### Service B: Notification Service

#### Business Capability
"Deliver notifications to users via multiple channels"

#### Responsibilities
- **Event Consumption**: Read events from Redis Streams
- **Idempotency**: Ensure duplicate events don't cause duplicate notifications
- **Template Management**: Store and render notification templates
- **Multi-Channel Delivery**: Send via email, Teams, etc.
- **Retry Logic**: Exponential backoff for failed deliveries
- **Delivery Tracking**: Record success/failure of each notification attempt
- **Dead-Letter Handling**: Identify permanently failed notifications
- **Status API**: Provide notification status to other services

#### What It Does NOT Do
- ❌ Make approval decisions (Workflow Service decides)
- ❌ Store request or user data (only caches needed fields from events)
- ❌ Directly access Workflow Service database
- ❌ Expose user management APIs

#### API Surface
```
Notifications:
  GET    /api/v1/notifications
  GET    /api/v1/notifications/{id}
  GET    /api/v1/notifications/{id}/status
  POST   /api/v1/notifications/{id}/retry

Templates:
  GET    /api/v1/templates
  POST   /api/v1/templates
  GET    /api/v1/templates/{id}
  PATCH  /api/v1/templates/{id}

Health:
  GET    /health
  GET    /ready
  GET    /metrics
```

#### Database Tables Owned
- `notification_events`
- `notification_templates`
- `notification_deliveries`

#### Events Consumed
- `request.submitted`
- `approval.required`
- `request.approved`
- `request.rejected`
- `approval.escalated`
- `request.cancelled`

#### Worker Process
**Separate Python process** (`notification-worker/`) that:
1. Connects to Redis Streams as consumer group
2. Reads events in batches
3. Checks idempotency (event_id already processed?)
4. Renders notification template
5. Sends via appropriate channel (email/Teams)
6. Records delivery status in database
7. Acknowledges message in Redis
8. Retries failures with exponential backoff

#### Configuration
```env
# Database
DATABASE_URL=postgresql://user:pass@host:5432/notification_db
DB_POOL_SIZE=10

# Redis
REDIS_URL=redis://host:6379
REDIS_STREAM_NAME=flowdesk_events
REDIS_CONSUMER_GROUP=notification_workers
REDIS_CONSUMER_NAME=worker_1

# Email (SMTP)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=notifications@company.com
SMTP_PASSWORD=<secret>
SMTP_FROM=FlowDesk <notifications@company.com>

# Microsoft Teams
TEAMS_WEBHOOK_URL=<webhook>
MS_GRAPH_CLIENT_ID=<client_id>
MS_GRAPH_CLIENT_SECRET=<secret>
MS_GRAPH_TENANT_ID=<tenant>

# Retry Configuration
MAX_RETRY_ATTEMPTS=5
INITIAL_RETRY_DELAY_SECONDS=30
MAX_RETRY_DELAY_SECONDS=3600
BACKOFF_MULTIPLIER=2

# Application
ENVIRONMENT=production
LOG_LEVEL=INFO

# Monitoring
OTEL_EXPORTER_OTLP_ENDPOINT=http://otel-collector:4318
PROMETHEUS_PORT=9091
```

---

## Service Communication

### Why Event-Driven Architecture?

**Problem:** Workflow Service needs to trigger notifications, but we want loose coupling.

**Option 1: Direct REST Call** (Rejected)
```python
# Workflow Service
async def approve_request(request_id):
    # Update request state
    request.state = "APPROVED"
    await db.commit()
    
    # Call Notification Service directly
    await http_client.post(
        "http://notification-service/api/v1/notifications",
        json={"type": "approval", "request_id": request_id}
    )
```

**Problems with Option 1:**
- ❌ Tight coupling (Workflow Service needs to know Notification Service URL)
- ❌ Synchronous (Workflow Service waits for notification to send)
- ❌ Failure cascade (if Notification Service down, approval fails)
- ❌ No retry (if network fails, notification lost)
- ❌ Hard to add new consumers (would need to call multiple services)

**Option 2: Event-Driven via Redis Streams** (Chosen)
```python
# Workflow Service
async def approve_request(request_id):
    async with db.transaction():
        # Update request state
        request.state = "APPROVED"
        await db.commit()
        
        # Write event to outbox (same transaction!)
        event = OutboxEvent(
            event_type="request.approved",
            payload={"request_id": request_id, ...}
        )
        db.add(event)
        await db.commit()
    
    # Background worker publishes to Redis asynchronously
```

**Benefits of Option 2:**
- ✅ Loose coupling (services don't know about each other)
- ✅ Asynchronous (approval completes immediately)
- ✅ Fault tolerant (event persists if Notification Service down)
- ✅ Automatic retry (worker retries failed events)
- ✅ Extensible (add new consumers without changing publisher)
- ✅ Audit trail (events stored in Redis)

### Transactional Outbox Pattern

**Problem:** How to ensure events are published when database transaction commits?

**Naive Approach (WRONG):**
```python
# This can lose events!
async def approve_request(request_id):
    await db.update_request(request_id, state="APPROVED")
    await db.commit()
    
    # What if this fails? Or server crashes here?
    await redis.publish("request.approved", {...})
```

**Transactional Outbox Pattern (CORRECT):**

```python
# Step 1: Write event to database table in same transaction
async def approve_request(request_id):
    async with db.transaction():
        # Business logic
        request.state = "APPROVED"
        db.add(request)
        
        # Write to outbox table
        event = OutboxEvent(
            event_id=generate_id(),
            event_type="request.approved",
            payload={...},
            published=False
        )
        db.add(event)
        
        await db.commit()
    # Transaction committed = event guaranteed in DB

# Step 2: Background worker publishes from outbox
async def outbox_publisher():
    while True:
        # Find unpublished events
        events = await db.query(OutboxEvent).filter_by(
            published=False
        ).limit(100).all()
        
        for event in events:
            try:
                # Publish to Redis
                await redis.xadd(
                    "flowdesk_events",
                    {
                        "event_id": event.event_id,
                        "event_type": event.event_type,
                        "payload": json.dumps(event.payload)
                    }
                )
                
                # Mark as published
                event.published = True
                event.published_at = datetime.utcnow()
                await db.commit()
                
            except Exception as e:
                logger.error(f"Failed to publish event {event.event_id}: {e}")
                # Will retry on next loop
        
        await asyncio.sleep(1)
```

**Why This Works:**
1. Event writes are **atomic** with business logic (same transaction)
2. If transaction fails, event is not written (consistent)
3. If publish fails, event remains in outbox (durable)
4. Worker retries until successful (reliable)
5. Event ID ensures idempotency (safe)

### Idempotent Event Processing

**Problem:** Same event might be delivered multiple times (network retry, worker restart, etc.)

**Solution:** Track processed event IDs

```python
# Notification Worker
async def process_event(event):
    event_id = event["event_id"]
    
    # Check if already processed
    existing = await db.query(NotificationEvent).filter_by(
        event_id=event_id
    ).first()
    
    if existing and existing.processed:
        logger.info(f"Event {event_id} already processed, skipping")
        await redis.xack("flowdesk_events", "notification_workers", event["id"])
        return
    
    # Process event
    async with db.transaction():
        # Create notification record
        notification = NotificationDelivery(
            event_id=event_id,
            recipient=event["payload"]["requester_email"],
            ...
        )
        db.add(notification)
        
        # Send notification
        await send_email(notification)
        
        # Mark event as processed
        event_record = NotificationEvent(
            event_id=event_id,
            processed=True,
            processed_at=datetime.utcnow()
        )
        db.add(event_record)
        
        await db.commit()
    
    # Acknowledge in Redis
    await redis.xack("flowdesk_events", "notification_workers", event["id"])
```

### Event Schema Versioning

**Problem:** Event schema might change over time

**Solution:** Include version in events, maintain backward compatibility

```python
# Version 1.0
{
    "event_id": "evt_123",
    "event_type": "request.approved",
    "event_version": "1.0",
    "payload": {
        "request_id": "req_456",
        "requester_email": "john@company.com"
    }
}

# Version 2.0 (added requester_name)
{
    "event_id": "evt_789",
    "event_type": "request.approved",
    "event_version": "2.0",
    "payload": {
        "request_id": "req_101",
        "requester_email": "jane@company.com",
        "requester_name": "Jane Doe"  # NEW FIELD
    }
}

# Consumer handles both versions
async def process_approval_event(event):
    version = event["event_version"]
    
    if version == "1.0":
        # Use email only
        recipient_display = event["payload"]["requester_email"]
    elif version >= "2.0":
        # Use name if available
        recipient_display = event["payload"].get(
            "requester_name", 
            event["payload"]["requester_email"]
        )
    
    await send_notification(recipient_display, ...)
```

---

## Data Ownership

### Principle: Each Service Owns Its Data

**Rule:** No direct database access between services. Period.

#### What Workflow Service Owns
- User accounts and authentication
- Department structure
- All request data (purchase, reimbursement, access)
- Approval policies and steps
- Complete audit history

#### What Notification Service Owns
- Notification templates
- Delivery records
- Retry attempts
- Processed event IDs

#### What Notification Service Does NOT Store
- ❌ Complete user profiles (only caches email from events)
- ❌ Request details beyond what's in event payload
- ❌ Approval logic or policies
- ❌ Authorization data

#### Data Duplication is OK

**Example:** Requester email appears in both services

**Workflow Service `users` table:**
```sql
id          | email                | full_name   | department_id
------------|----------------------|-------------|---------------
usr_123     | john@company.com     | John Doe    | dept_456
```

**Notification Service `notification_deliveries` table:**
```sql
id       | recipient_email      | subject                 | status
---------|----------------------|-------------------------|--------
not_789  | john@company.com     | Request Approved        | SENT
```

**Why This is OK:**
- Notification Service doesn't query Workflow Service database
- Email is immutable enough for notification purposes
- If email changes, future events will have new email
- Old notifications correctly show email at the time

**Why This is Better Than Joining:**
- Independent deployment
- No shared database credentials
- Failure isolation
- Independent scaling

---

## Service Contracts

### API Contract: REST

**Contract Definition:** OpenAPI 3.0 specification

**Example: Workflow Service**
```yaml
openapi: 3.0.0
info:
  title: FlowDesk Workflow API
  version: 1.0.0

paths:
  /api/v1/requests/purchase:
    post:
      summary: Create purchase request
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: object
              required:
                - title
                - description
                - amount
                - currency
                - justification
                - required_date
              properties:
                title:
                  type: string
                  maxLength: 200
                amount:
                  type: number
                  format: decimal
                  minimum: 0.01
      responses:
        '201':
          description: Request created
          content:
            application/json:
              schema:
                type: object
                properties:
                  request_id:
                    type: string
                  request_number:
                    type: string
                  state:
                    type: string
                    enum: [DRAFT, SUBMITTED]
        '400':
          description: Validation error
        '401':
          description: Unauthorized
        '422':
          description: Business rule violation
```

**Contract Testing:**
```python
# Test that API matches OpenAPI spec
def test_create_purchase_request_matches_spec():
    response = client.post(
        "/api/v1/requests/purchase",
        json={
            "title": "Test",
            "amount": 100.00,
            ...
        }
    )
    
    assert response.status_code == 201
    data = response.json()
    
    # Verify response schema
    assert "request_id" in data
    assert "request_number" in data
    assert "state" in data
    assert data["state"] in ["DRAFT", "SUBMITTED"]
```

### Event Contract: Schema Registry

**Contract Definition:** JSON Schema for each event type

**Example: request.approved event**
```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "title": "RequestApprovedEvent",
  "type": "object",
  "required": ["event_id", "event_type", "event_version", "timestamp", "payload"],
  "properties": {
    "event_id": {
      "type": "string",
      "pattern": "^evt_[a-zA-Z0-9]+$"
    },
    "event_type": {
      "type": "string",
      "enum": ["request.approved"]
    },
    "event_version": {
      "type": "string",
      "pattern": "^\\d+\\.\\d+$"
    },
    "timestamp": {
      "type": "string",
      "format": "date-time"
    },
    "payload": {
      "type": "object",
      "required": ["request_id", "requester_email", "approver_name"],
      "properties": {
        "request_id": {"type": "string"},
        "requester_email": {"type": "string", "format": "email"},
        "approver_name": {"type": "string"},
        "amount": {"type": "number"},
        "currency": {"type": "string"}
      }
    }
  }
}
```

**Contract Testing:**
```python
# Test that published events match schema
async def test_approval_event_schema():
    # Approve a request
    await workflow_service.approve_request("req_123", "mgr_456")
    
    # Read event from Redis
    events = await redis.xread({"flowdesk_events": "0"}, count=1)
    event = events[0][1][0][1]
    
    # Validate against schema
    event_data = json.loads(event["payload"])
    jsonschema.validate(event_data, REQUEST_APPROVED_SCHEMA)
```

---

## Failure Handling

### Failure Scenarios

#### Scenario 1: Notification Service is Down

**What Happens:**
1. Workflow Service approves request ✅
2. Event written to outbox table ✅
3. Event published to Redis Streams ✅
4. Notification Worker is offline ❌
5. Event remains in Redis Stream (persisted)
6. When Notification Service restarts, worker picks up event ✅
7. Notification sent ✅

**Result:** No data loss, eventual consistency

#### Scenario 2: Redis is Down

**What Happens:**
1. Workflow Service approves request ✅
2. Event written to outbox table ✅
3. Outbox publisher tries to publish to Redis ❌
4. Publish fails, event remains in outbox (published=false) ✅
5. Outbox publisher retries every 1 second
6. When Redis restarts, next retry succeeds ✅
7. Event published, notification sent ✅

**Result:** No data loss, automatic recovery

#### Scenario 3: Database Transaction Fails

**What Happens:**
1. Workflow Service starts approval
2. Database transaction begins
3. Update request state
4. Write event to outbox
5. Database error occurs ❌
6. Transaction rolled back ✅
7. Request state unchanged ✅
8. Event not written ✅
9. HTTP 500 returned to client
10. Client can retry ✅

**Result:** Consistent state, no partial updates

#### Scenario 4: Duplicate Event Delivery

**What Happens:**
1. Event published to Redis ✅
2. Worker processes event, sends notification ✅
3. Worker crashes before acknowledging in Redis ❌
4. Worker restarts, reads same event again
5. Worker checks event_id in database
6. Event already marked as processed ✅
7. Worker skips sending duplicate notification ✅
8. Worker acknowledges in Redis ✅

**Result:** Idempotency prevents duplicate notifications

#### Scenario 5: Email Service Unavailable

**What Happens:**
1. Event processed by worker ✅
2. Attempt to send email ❌
3. SMTP connection fails
4. Worker marks notification as RETRY ✅
5. Sets next_retry_at = now + 30 seconds
6. Worker acknowledges event in Redis (processed successfully) ✅
7. Background retry job picks up failed notification
8. Retries with exponential backoff: 30s, 60s, 120s, 240s, 480s
9. After 5 failures, marks as FAILED and moves to dead-letter ✅
10. Alert sent to operations team ✅

**Result:** Automatic retry with backoff, eventual failure alerting

### Circuit Breaker Pattern

**Problem:** Don't want to keep hammering a failing external service

**Solution:** Circuit breaker for SMTP and Teams API

```python
class CircuitBreaker:
    def __init__(self, failure_threshold=5, timeout=60):
        self.failure_count = 0
        self.failure_threshold = failure_threshold
        self.timeout = timeout
        self.last_failure_time = None
        self.state = "CLOSED"  # CLOSED, OPEN, HALF_OPEN
    
    async def call(self, func, *args, **kwargs):
        if self.state == "OPEN":
            if datetime.now() - self.last_failure_time > timedelta(seconds=self.timeout):
                self.state = "HALF_OPEN"
            else:
                raise CircuitOpenError("Circuit breaker is OPEN")
        
        try:
            result = await func(*args, **kwargs)
            
            if self.state == "HALF_OPEN":
                self.state = "CLOSED"
                self.failure_count = 0
            
            return result
            
        except Exception as e:
            self.failure_count += 1
            self.last_failure_time = datetime.now()
            
            if self.failure_count >= self.failure_threshold:
                self.state = "OPEN"
                logger.error(f"Circuit breaker opened after {self.failure_count} failures")
            
            raise

# Usage
smtp_circuit_breaker = CircuitBreaker(failure_threshold=3, timeout=60)

async def send_email_with_circuit_breaker(recipient, subject, body):
    try:
        await smtp_circuit_breaker.call(
            smtp_client.send_email,
            recipient, subject, body
        )
    except CircuitOpenError:
        logger.warning("SMTP circuit breaker is open, skipping email send")
        # Mark as failed, will retry later when circuit closes
        raise
```

---

## Independent Deployment

### Deployment Independence Checklist

#### Can Each Service Deploy Independently?

**Workflow Service:**
- ✅ Has its own Dockerfile
- ✅ Has its own database (workflow_db)
- ✅ Has its own environment variables
- ✅ Has its own CI/CD pipeline
- ✅ Can start without Notification Service running
- ✅ Continues to work if Notification Service crashes
- ✅ Can be scaled independently (multiple instances)

**Notification Service:**
- ✅ Has its own Dockerfile
- ✅ Has its own database (notification_db)
- ✅ Has its own environment variables
- ✅ Has its own CI/CD pipeline
- ✅ Can start without Workflow Service running
- ✅ Reads events from Redis (async, no direct dependency)
- ✅ Can be scaled independently (worker pool)

#### Deployment Scenarios

**Scenario 1: Deploy Workflow Service Only**
```bash
# Build and deploy Workflow Service
cd services/workflow-service
docker build -t flowdesk-workflow:1.2.0 .
docker push flowdesk-workflow:1.2.0

# Deploy to production
kubectl set image deployment/workflow-service \
    workflow-service=flowdesk-workflow:1.2.0

# Notification Service continues running with old version
# No downtime, no coordination required
```

**Scenario 2: Deploy Notification Service Only**
```bash
# Build and deploy Notification Service
cd services/notification-service
docker build -t flowdesk-notification:2.1.0 .
docker push flowdesk-notification:2.1.0

# Deploy to production
kubectl set image deployment/notification-service \
    notification-service=flowdesk-notification:2.1.0

# Workflow Service unaffected
# Events continue to publish
# New worker version processes events
```

**Scenario 3: Deploy Both (Order Doesn't Matter)**
```bash
# Can deploy in any order
# No database migrations conflict
# No API breaking changes (versioned endpoints)

# Option A: Workflow first
deploy_workflow_service
deploy_notification_service

# Option B: Notification first
deploy_notification_service
deploy_workflow_service

# Both work fine due to event-driven architecture
```

### Database Migration Independence

**Each service manages its own migrations:**

**Workflow Service:**
```bash
cd services/workflow-service
alembic upgrade head  # Only touches workflow_db
```

**Notification Service:**
```bash
cd services/notification-service
alembic upgrade head  # Only touches notification_db
```

**No coordination required:**
- Services don't share tables
- No foreign keys across databases
- Migrations can run in any order
- Rollback one service doesn't affect the other

### API Versioning for Backward Compatibility

**Problem:** What if we need to change an event schema?

**Solution:** Version all APIs and events

```python
# Old consumers still work with v1 events
{
    "event_version": "1.0",
    "event_type": "request.approved",
    ...
}

# New consumers can use v2 events
{
    "event_version": "2.0",
    "event_type": "request.approved",
    ...
}

# Publisher sends both versions during transition period
await publish_event("request.approved", payload, version="1.0")
await publish_event("request.approved", payload_v2, version="2.0")

# After all consumers upgraded to v2, stop publishing v1
```

---

## Testing Strategy

### Unit Tests (Per Service)

**Workflow Service Unit Tests:**
```python
# Test approval policy evaluation
def test_approval_policy_high_value_purchase():
    policy = ApprovalPolicyService()
    request = PurchaseRequest(amount=15000)
    
    approvers = policy.get_required_approvers(request)
    
    assert approvers == ["MANAGER", "FINANCE", "FINANCE_DIRECTOR"]

# Test state machine
def test_invalid_state_transition():
    request = Request(state="APPROVED")
    
    with pytest.raises(InvalidStateTransition):
        request.transition_to("PENDING_MANAGER")
```

**Notification Service Unit Tests:**
```python
# Test template rendering
def test_render_approval_notification():
    template = NotificationTemplate(
        body="Request {{request_id}} approved by {{approver_name}}"
    )
    
    rendered = template.render({
        "request_id": "REQ-123",
        "approver_name": "Jane Manager"
    })
    
    assert rendered == "Request REQ-123 approved by Jane Manager"

# Test idempotency check
async def test_duplicate_event_skipped():
    event_id = "evt_123"
    
    # Process once
    await process_event({"event_id": event_id, ...})
    
    # Process again
    result = await process_event({"event_id": event_id, ...})
    
    assert result.skipped == True
    assert result.reason == "Already processed"
```

### Integration Tests (Per Service)

**Workflow Service Integration Tests:**
```python
# Test complete request creation with database
async def test_create_purchase_request_end_to_end():
    response = await client.post(
        "/api/v1/requests/purchase",
        json={
            "title": "Test Purchase",
            "amount": 5000,
            ...
        },
        headers={"Authorization": f"Bearer {employee_token}"}
    )
    
    assert response.status_code == 201
    data = response.json()
    
    # Verify in database
    request = await db.query(Request).filter_by(
        id=data["request_id"]
    ).first()
    assert request.state == "SUBMITTED"
    
    # Verify approval step created
    steps = await db.query(ApprovalStep).filter_by(
        request_id=request.id
    ).all()
    assert len(steps) == 2  # Manager + Finance
```

**Notification Service Integration Tests:**
```python
# Test event consumption with Redis and database
async def test_consume_approval_event():
    # Publish test event to Redis
    await redis.xadd("flowdesk_events", {
        "event_id": "evt_test_123",
        "event_type": "request.approved",
        "payload": json.dumps({
            "requester_email": "test@company.com",
            ...
        })
    })
    
    # Worker processes event
    await worker.process_events()
    
    # Verify notification created
    notification = await db.query(NotificationDelivery).filter_by(
        event_id="evt_test_123"
    ).first()
    
    assert notification is not None
    assert notification.recipient_email == "test@company.com"
    assert notification.status == "SENT"
```

### Contract Tests (Between Services)

```python
# Test that Workflow Service publishes events Notification Service expects
async def test_workflow_publishes_valid_approval_event():
    # Approve request in Workflow Service
    await workflow_service.approve_request("req_123", "mgr_456")
    
    # Read published event
    events = await redis.xread({"flowdesk_events": "0"}, count=1)
    event_data = json.loads(events[0][1][0][1]["payload"])
    
    # Validate against Notification Service's expected schema
    jsonschema.validate(event_data, NOTIFICATION_SERVICE_SCHEMA)
    
    # Verify required fields present
    assert "event_id" in event_data
    assert "event_type" in event_data
    assert "payload" in event_data
    assert "requester_email" in event_data["payload"]

# Test that Notification Service handles all event types Workflow publishes
@pytest.mark.parametrize("event_type", [
    "request.submitted",
    "request.approved",
    "request.rejected",
    "approval.escalated"
])
async def test_notification_service_handles_all_event_types(event_type):
    # Worker should have handler for each event type
    assert event_type in worker.event_handlers
    
    # Handler should not raise exception
    test_event = create_test_event(event_type)
    await worker.process_event(test_event)  # Should not raise
```

### End-to-End Tests (Full System)

```python
# Test complete approval flow across both services
async def test_complete_approval_workflow():
    # 1. Employee creates request (Workflow Service)
    create_response = await client.post(
        "/api/v1/requests/purchase",
        json={"title": "E2E Test", "amount": 5000, ...},
        headers={"Authorization": f"Bearer {employee_token}"}
    )
    assert create_response.status_code == 201
    request_id = create_response.json()["request_id"]
    
    # 2. Manager approves (Workflow Service)
    approve_response = await client.post(
        f"/api/v1/requests/{request_id}/approve",
        headers={"Authorization": f"Bearer {manager_token}"}
    )
    assert approve_response.status_code == 200
    
    # 3. Wait for event processing
    await asyncio.sleep(2)
    
    # 4. Verify notification sent (Notification Service)
    notifications = await notification_client.get(
        "/api/v1/notifications",
        params={"correlation_id": request_id}
    )
    assert len(notifications.json()) >= 1
    notification = notifications.json()[0]
    assert notification["status"] == "SENT"
    assert "approved" in notification["subject"].lower()
    
    # 5. Verify request state updated (Workflow Service)
    request = await client.get(
        f"/api/v1/requests/{request_id}",
        headers={"Authorization": f"Bearer {employee_token}"}
    )
    assert request.json()["state"] == "APPROVED"
```

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | January 2027 | System Architect | Initial microservices design document |

---

**Document Status:** ✅ **Approved for Implementation**
