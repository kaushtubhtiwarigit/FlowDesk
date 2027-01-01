# FlowDesk - Product Requirements Document

**Version:** 1.0  
**Last Updated:** January 2027  
**Status:** Phase 1 - Requirements Finalized

---

## Executive Summary

FlowDesk is an enterprise workflow automation platform that centralizes and automates internal company request and approval processes. It replaces manual, email-based workflows with a structured, auditable, and configurable approval system.

---

## Business Problem

### Current State

Organizations currently handle internal requests through:
- Email threads with multiple stakeholders
- Spreadsheet-based tracking systems
- Manual follow-ups and status checks
- Inconsistent approval processes
- Limited visibility into request status
- No centralized audit trail
- Difficulty enforcing approval policies
- Manual escalation of overdue approvals

### Pain Points

**For Employees:**
- No visibility into approval status
- Unclear approval timelines
- Lost or missed email approvals
- Difficulty tracking multiple requests

**For Managers:**
- Approval requests buried in email
- No prioritization mechanism
- Difficulty tracking pending approvals
- Manual reminder sending

**For Finance:**
- Late visibility into high-value purchases
- Difficulty enforcing spending policies
- Manual budget tracking
- No consolidated spending analytics

**For Administrators:**
- No centralized user or policy management
- Limited audit capability
- Difficulty changing approval thresholds
- No system-wide visibility

---

## Proposed Solution

FlowDesk provides:

1. **Structured Request Submission** - Employees submit standardized requests through a user-friendly interface
2. **Automated Routing** - Requests automatically route to appropriate approvers based on configurable policies
3. **Multi-Stage Approvals** - Support for sequential approval chains (Manager → Finance → Administrator)
4. **Real-Time Notifications** - Automatic notifications via email and Microsoft Teams
5. **Status Tracking** - Real-time visibility into request status and approval history
6. **Analytics Dashboard** - Spending trends, approval metrics, and operational insights
7. **Audit Trail** - Complete history of all actions and state transitions
8. **Policy Configuration** - Administrators can modify approval thresholds without code changes

---

## Target Users

### 1. Employee (Requester)
- **Primary Goal:** Submit requests and track their progress
- **Key Activities:**
  - Submit purchase requests
  - Submit expense reimbursements
  - Request internal resource access
  - Upload supporting documents
  - Track request status
  - View approval history

### 2. Manager (Approver)
- **Primary Goal:** Review and approve department requests efficiently
- **Key Activities:**
  - View pending approvals
  - Approve or reject requests
  - Add rejection reasons
  - Monitor overdue approvals
  - Review department spending trends

### 3. Finance (Financial Approver)
- **Primary Goal:** Control spending and enforce financial policies
- **Key Activities:**
  - Review high-value purchase requests
  - Approve or reject financial requests
  - View company-wide spending analytics
  - Monitor reimbursement patterns
  - Enforce budget compliance

### 4. Administrator (System Admin)
- **Primary Goal:** Manage users, departments, and system configuration
- **Key Activities:**
  - Manage employee records
  - Configure departments and role assignments
  - Set approval thresholds and policies
  - View system-wide audit logs
  - Monitor workflow activity and system health

---

## User Roles and Permissions

| Role | Permissions |
|------|-------------|
| **Employee** | Submit requests, view own requests, upload attachments, cancel own draft requests |
| **Manager** | All Employee permissions + approve/reject requests from assigned department, view department analytics |
| **Finance** | All Employee permissions + approve/reject high-value requests, view financial analytics across all departments |
| **Administrator** | All permissions + manage users, configure departments, set approval policies, view all audit logs, system configuration |

---

## Functional Requirements

### FR-1: Request Management

#### FR-1.1: Purchase Request
**As an employee, I want to submit purchase requests so that I can obtain approval for business expenditures.**

**Fields:**
- Request title (required, max 200 characters)
- Description (required, max 2000 characters)
- Department (required, auto-populated from user profile)
- Amount (required, positive number, 2 decimal places)
- Currency (required, default USD)
- Business justification (required, max 1000 characters)
- Required date (required, future date)
- Supporting document (optional, PDF/DOCX/XLSX, max 10MB)

**Validation Rules:**
- Amount must be greater than 0
- Required date must be at least 3 business days in the future
- Title cannot contain special characters that could cause injection attacks
- File type must be in allowlist

**Approval Logic:**
- Amount < $1,000: Manager approval only
- Amount >= $1,000 and < $10,000: Manager + Finance approval
- Amount >= $10,000: Manager + Finance approval + Finance Director review
- Thresholds configurable by Administrator

#### FR-1.2: Expense Reimbursement
**As an employee, I want to submit reimbursement requests so that I can recover business expenses.**

**Fields:**
- Expense category (required, dropdown: Travel, Meals, Office Supplies, Training, Other)
- Amount (required, positive number, 2 decimal places)
- Date of expense (required, past date within 90 days)
- Description (required, max 1000 characters)
- Receipt attachment (required, image or PDF, max 5MB)
- Business justification (required, max 1000 characters)

**Validation Rules:**
- Expense date cannot be more than 90 days in the past
- Expense date cannot be in the future
- Receipt is mandatory for all reimbursements
- Amount must match receipt (manual verification by approver)

**Approval Logic:**
- Amount < $500: Manager approval only
- Amount >= $500: Manager + Finance approval

#### FR-1.3: Access Request
**As an employee, I want to request access to internal resources so that I can perform my job duties.**

**Fields:**
- Resource type (required, dropdown: Application, Server, Database, Network Share, VPN, Other)
- Resource name (required, max 200 characters)
- Access level (required, dropdown: Read, Write, Admin)
- Business justification (required, max 1000 characters)
- Required date (required, future date)
- Duration (required, dropdown: Temporary - 30 days, Temporary - 90 days, Permanent)

**Approval Logic:**
- All access requests: Manager approval required
- Admin access or permanent access: Manager + Administrator approval

### FR-2: Approval Workflow

#### FR-2.1: Approval States
**Request Lifecycle States:**
1. `DRAFT` - Request created but not submitted
2. `SUBMITTED` - Request submitted, awaiting first approval
3. `PENDING_MANAGER` - Awaiting manager decision
4. `PENDING_FINANCE` - Manager approved, awaiting Finance
5. `PENDING_ADMIN` - Awaiting Administrator approval (access requests)
6. `APPROVED` - All required approvals obtained
7. `REJECTED` - Rejected by any approver
8. `CANCELLED` - Cancelled by requester (only in DRAFT or SUBMITTED state)
9. `ESCALATED` - Overdue and escalated to higher authority

**Valid State Transitions:**
```
DRAFT → SUBMITTED
SUBMITTED → PENDING_MANAGER
PENDING_MANAGER → PENDING_FINANCE (if required)
PENDING_MANAGER → PENDING_ADMIN (access requests)
PENDING_MANAGER → APPROVED (no further approval required)
PENDING_MANAGER → REJECTED
PENDING_FINANCE → APPROVED
PENDING_FINANCE → REJECTED
PENDING_ADMIN → APPROVED
PENDING_ADMIN → REJECTED
SUBMITTED → ESCALATED (after configured timeout)
PENDING_* → ESCALATED (after configured timeout)
DRAFT → CANCELLED
SUBMITTED → CANCELLED
```

#### FR-2.2: Approval Actions
**Manager/Finance/Admin Actions:**
- **Approve** - Move request to next state or mark as approved
- **Reject** - Mark request as rejected (requires reason)
- **Request More Information** - Return to requester with questions (future enhancement)

**Rejection Requirements:**
- Reason is mandatory (min 20 characters, max 500 characters)
- Rejection is final (no re-submission, must create new request)
- Requester receives immediate notification

#### FR-2.3: Approval Policies
**As an administrator, I want to configure approval policies so that the system adapts to changing business requirements without code changes.**

**Configurable Parameters:**
- Purchase request thresholds (low, medium, high)
- Reimbursement thresholds
- Approval timeout periods (days)
- Escalation rules
- Department-specific overrides

**Example Policy:**
```json
{
  "purchase_request": {
    "thresholds": [
      {"max_amount": 1000, "approvers": ["MANAGER"]},
      {"max_amount": 10000, "approvers": ["MANAGER", "FINANCE"]},
      {"max_amount": null, "approvers": ["MANAGER", "FINANCE", "FINANCE_DIRECTOR"]}
    ]
  },
  "escalation": {
    "manager_response_days": 3,
    "finance_response_days": 5,
    "escalation_target": "DEPARTMENT_HEAD"
  }
}
```

### FR-3: Notifications

#### FR-3.1: Email Notifications
**Triggered Events:**
- Request submitted → Notify first approver
- Request approved → Notify requester and next approver (if any)
- Request rejected → Notify requester with reason
- Request escalated → Notify escalation target and original approver
- Reminder for pending approval → Notify approver (1 day before deadline)

**Email Content:**
- Subject line with request type and ID
- Summary of request details
- Direct link to approval action
- Current status and next steps

#### FR-3.2: Microsoft Teams Notifications
**Adaptive Card Format:**
- Request summary
- Requester name and department
- Amount (for financial requests)
- Approval deadline
- Quick approve/reject buttons (direct to Power Automate approval)

### FR-4: Analytics and Reporting

#### FR-4.1: Employee Dashboard
- My pending requests
- My approved requests (last 30 days)
- My rejected requests (last 30 days)
- Average approval time for my requests

#### FR-4.2: Manager Dashboard
- Pending approvals (count and list)
- Overdue approvals (count and list)
- Department spending (current month vs. previous month)
- Approval rate (approved vs. rejected)
- Average time to decision

#### FR-4.3: Finance Dashboard
- Total spending by department (current month)
- High-value requests pending
- Reimbursement trends (by category)
- Budget vs. actual spending
- Rejection rate and common reasons

#### FR-4.4: Administrator Dashboard
- System-wide request volume (by type and status)
- Average approval time by department
- User activity metrics
- System health indicators
- Audit log summary

### FR-5: Audit and Compliance

#### FR-5.1: Audit Logging
**All logged events:**
- User authentication and authorization attempts
- Request creation, modification, submission
- Approval decisions (approve/reject)
- Policy configuration changes
- User and department management actions
- Failed authorization attempts
- State transition errors

**Audit Log Fields:**
- Timestamp (UTC)
- User ID and username
- Action type
- Resource type and ID
- Old state and new state
- IP address
- User agent
- Result (success/failure)
- Failure reason (if applicable)

#### FR-5.2: Audit Log Viewing
**As an administrator, I want to view audit logs so that I can investigate security events and compliance questions.**

**Filtering:**
- Date range
- User
- Action type
- Resource type
- Result (success/failure)

**Export:**
- CSV format
- Date range limited to 90 days per export

---

## Non-Functional Requirements

### NFR-1: Security

#### Authentication
- Microsoft Entra ID OAuth 2.0 / OIDC integration for Power Platform
- JWT-based authentication for web dashboard
- Token expiry: 1 hour (configurable)
- Refresh token rotation supported
- Secure password hashing (Argon2 or bcrypt) for local development accounts

#### Authorization
- Role-based access control (RBAC)
- Department-level isolation (managers see only their department)
- Resource-level authorization checks
- Principle of least privilege

#### Data Protection
- TLS 1.3 for all external communication
- Encrypted database connections
- Secure credential storage (environment variables, never in code)
- Sanitized logging (no passwords, tokens, or PII in logs)
- File upload validation and scanning

#### API Security
- Input validation on all endpoints (Pydantic models)
- Rate limiting (100 requests per minute per user)
- CORS allowlisting
- Protection against SQL injection, XSS, CSRF
- Idempotency keys for critical operations
- Request signing for service-to-service communication

### NFR-2: Performance

- API response time: < 200ms (p95) for read operations
- API response time: < 500ms (p95) for write operations
- Database query optimization with appropriate indexes
- Pagination for large result sets (max 100 items per page)
- Asynchronous processing for notifications and background tasks
- Connection pooling for database connections
- Redis caching where appropriate

### NFR-3: Reliability

- Service availability: 99.5% uptime target
- Graceful degradation (notification failures don't block approvals)
- Database transaction integrity
- Idempotent event processing
- Retry logic with exponential backoff
- Dead-letter queue for failed events
- Health check endpoints for all services
- Circuit breaker pattern for external dependencies

### NFR-4: Scalability

- Horizontal scaling capability for stateless services
- Database connection pooling
- Async background workers for long-running tasks
- Event-driven architecture between services
- Independent service deployment
- Redis Streams for distributed message passing

### NFR-5: Observability

- Structured JSON logging
- Distributed tracing with OpenTelemetry
- Prometheus metrics collection
- Grafana dashboards
- Request correlation IDs
- Service health and readiness endpoints
- Alert definitions for critical failures

### NFR-6: Maintainability

- Clear service boundaries
- Comprehensive API documentation (OpenAPI/Swagger)
- Database migrations (Alembic)
- Automated testing (unit, integration, E2E)
- Code linting and formatting
- Type checking (TypeScript, Python type hints)
- Conventional commit messages
- Pull request templates

### NFR-7: Usability

- Responsive web design (mobile, tablet, desktop)
- Accessible UI (WCAG 2.1 AA compliance goal)
- Clear error messages
- Loading states and progress indicators
- Empty states with helpful guidance
- Keyboard navigation support
- Consistent design system

---

## Edge Cases and Failure Scenarios

### Edge Case 1: Approver is the Requester
**Scenario:** Employee submits a request that would normally route to themselves as the approver.

**Solution:** 
- System detects self-approval scenario
- Automatically escalates to next level (e.g., skip manager, go directly to Finance or department head)
- Log this as an automatic escalation

### Edge Case 2: Approver on Leave
**Scenario:** Manager is on vacation when approval is required.

**Solution:**
- System sends reminder after 2 days
- Escalates to department head after configured timeout
- Administrator can manually reassign pending approvals

### Edge Case 3: Department Manager Not Assigned
**Scenario:** Employee's department has no assigned manager.

**Solution:**
- Request creation fails with clear error message
- Administrator receives alert to configure department manager
- Employee sees error: "Your department manager is not configured. Please contact HR or IT support."

### Edge Case 4: Duplicate Submission
**Scenario:** User submits the same request multiple times (double-click, network retry, etc.).

**Solution:**
- Implement idempotency keys
- Return existing request if duplicate detected within 5-minute window
- Log duplicate attempt

### Edge Case 5: Approval After Request Cancellation
**Scenario:** Approver attempts to approve a request that has been cancelled.

**Solution:**
- State validation before accepting approval
- Return error if request not in valid state
- Notify approver that request was cancelled

### Edge Case 6: Concurrent Approval Attempts
**Scenario:** Manager and Finance both try to approve at the same moment (should only be one at a time).

**Solution:**
- Database row-level locking
- Optimistic concurrency control with version numbers
- Second attempt returns conflict error

### Edge Case 7: Service Communication Failure
**Scenario:** Workflow Service publishes an event, but Notification Service is down.

**Solution:**
- Event remains in Redis Stream
- Notification Service processes on restart
- Idempotent processing prevents duplicate notifications
- Dead-letter queue after max retries (5 attempts)

### Edge Case 8: Invalid File Upload
**Scenario:** User attempts to upload executable or malicious file.

**Solution:**
- File type validation (allowlist only: PDF, DOCX, XLSX, PNG, JPG)
- File size validation (max 10MB)
- Virus scanning integration (future enhancement)
- Reject with clear error message

### Edge Case 9: Approval Policy Change Mid-Flight
**Scenario:** Administrator changes approval thresholds while requests are in progress.

**Solution:**
- Policy changes apply only to new requests
- In-flight requests continue with original policy
- Policy version stored with each request

### Edge Case 10: Database Connection Loss
**Scenario:** Database becomes unavailable during a critical operation.

**Solution:**
- Connection retry logic (3 attempts)
- Transaction rollback
- Return 503 Service Unavailable
- Health check endpoint reports unhealthy
- Alert triggered for operations team

---

## Acceptance Criteria

### Sprint 1: Core Workflow Service
- [ ] Employee can create a purchase request via API
- [ ] Request validation enforces all required fields
- [ ] Approval policy correctly determines approval chain based on amount
- [ ] Manager can retrieve pending requests for their department
- [ ] Manager cannot access requests from other departments
- [ ] Approval state transitions enforce valid state machine
- [ ] All state transitions logged to audit table
- [ ] Pytest coverage > 80% for workflow service

### Sprint 2: Notification Service
- [ ] Workflow Service publishes events to Redis Streams
- [ ] Notification Service consumes events successfully
- [ ] Duplicate events are detected and skipped
- [ ] Failed notifications retry with exponential backoff
- [ ] Notification Service has independent database
- [ ] Service-to-service communication does not use direct database access
- [ ] Contract tests validate event schema compatibility

### Sprint 3: React Dashboard
- [ ] User can log in and receive JWT token
- [ ] Dashboard displays role-appropriate navigation
- [ ] Manager sees pending approvals list
- [ ] Request detail page shows complete approval history
- [ ] Approve action successfully updates request state
- [ ] Reject action requires reason and validates minimum length
- [ ] Frontend handles API errors gracefully
- [ ] Loading and empty states implemented

### Sprint 4: Power Platform Integration
- [ ] Power Apps Canvas App successfully calls custom connector
- [ ] Custom connector authenticates against Workflow Service
- [ ] Power Automate flow triggers on form submission
- [ ] Approvals connector sends approval request to manager
- [ ] Manager approval result updates backend via API
- [ ] End-to-end approval flow works from Power Apps to React dashboard
- [ ] Documentation clearly identifies simulated vs. tested features

### Sprint 5: Monitoring and Observability
- [ ] Prometheus scrapes metrics from all services
- [ ] Grafana displays service health dashboard
- [ ] OpenTelemetry traces span both services
- [ ] Trace shows request from API → Redis → Notification processing
- [ ] Structured logs include correlation IDs
- [ ] Alert rules defined for service downtime and error rates

### Sprint 6: Security and Testing
- [ ] Security tests verify authorization boundaries
- [ ] Unauthorized user cannot access protected endpoints
- [ ] Manager cannot approve requests outside department
- [ ] SQL injection attempts fail safely
- [ ] Secrets not present in logs or source code
- [ ] E2E test completes full approval workflow
- [ ] Contract tests pass between services

### Sprint 7: Deployment
- [ ] Docker Compose starts all services successfully
- [ ] Services pass health checks
- [ ] Frontend accessible via reverse proxy
- [ ] Database migrations run on empty database
- [ ] GitHub Actions workflow passes
- [ ] Deployment documentation tested and accurate

---

## Out of Scope (Version 1.0)

The following features are explicitly excluded from initial implementation:

1. Mobile native applications (iOS/Android)
2. Offline mode
3. Multi-language support (English only)
4. Advanced reporting (BI tool integration)
5. Integration with external procurement systems
6. Automated budget checking against financial systems
7. Contract management
8. Invoice processing
9. Supplier management
10. Real-time chat or collaboration features
11. File versioning
12. Automated virus scanning (documented, not implemented)
13. SSO providers other than Microsoft Entra ID
14. Multi-tenancy

---

## Dependencies and Assumptions

### Technical Dependencies
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Redis 7+
- Docker and Docker Compose
- Microsoft 365 tenant (for Power Platform, may be simulated if unavailable)
- AWS account (for deployment)

### Assumptions
1. Single-tenant deployment (one company per instance)
2. All users have email addresses
3. English language only
4. US currency primary (USD)
5. Standard business hours (9 AM - 5 PM for escalation timing)
6. Maximum 1,000 employees per deployment
7. Maximum 50 departments
8. Internet connectivity required (no offline mode)

### Known Limitations
1. Power Platform features require Microsoft 365 license with Power Apps and Power Automate
2. Teams notifications require Microsoft Teams deployment
3. Full virus scanning requires external service (integration documented, not implemented)
4. Production deployment requires AWS account and associated costs
5. Some features may be documented/simulated if external dependencies unavailable

---

## Success Metrics

### User Adoption Metrics
- Number of requests submitted through FlowDesk vs. email
- User login frequency
- Time to first request submission

### Process Efficiency Metrics
- Average approval time (target: < 24 hours for standard requests)
- Approval overdue rate (target: < 5%)
- Request rejection rate
- Resubmission rate

### System Performance Metrics
- API response time p95 (target: < 500ms)
- System uptime (target: 99.5%)
- Background job success rate (target: > 99%)
- Event processing lag (target: < 1 minute)

### Business Value Metrics
- Reduction in approval process time
- Increase in approval process visibility
- Reduction in lost or forgotten approvals
- Audit trail completeness

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | January 2027 | System Architect | Initial requirements document |

---

## Glossary

- **Approval Chain**: Sequence of approvers required for a request type
- **Approval Policy**: Configurable rules determining approval requirements
- **Escalation**: Automatic routing to higher authority when approval overdue
- **Idempotency**: Property ensuring duplicate operations produce same result
- **Outbox Pattern**: Transactional event publishing pattern
- **State Machine**: Defined set of valid states and transitions
- **Tenant**: Single organization deployment instance

---

**Document Status:** ✅ **Approved for Implementation**
