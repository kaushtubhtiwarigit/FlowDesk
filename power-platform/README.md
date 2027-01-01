# FlowDesk Power Platform Integration

Microsoft Power Platform components for FlowDesk.

## Components

### 1. Power Apps Canvas App
**Purpose:** Employee-facing interface for submitting and tracking requests

**Screens:**
- Home Dashboard
- New Purchase Request
- New Reimbursement Request  
- New Access Request
- My Requests List
- Request Detail View

**Location:** `power-apps/FlowDesk-Employee-App.msapp`

### 2. Power Automate Flows
**Purpose:** Approval workflow orchestration

**Flows:**
- Purchase Request Approval Flow
- Expense Reimbursement Approval Flow
- Access Request Approval Flow
- Overdue Approval Escalation (Scheduled)

**Location:** `power-automate/flows/`

### 3. Custom Connector
**Purpose:** Connect Power Platform to FlowDesk Workflow Service APIs

**Location:** `custom-connector/FlowDesk-API-Connector.swagger.json`

## Prerequisites

- Microsoft 365 account with Power Apps and Power Automate licenses
- Power Platform environment (development/production)
- FlowDesk Workflow Service running and accessible
- (Optional) Premium connectors for advanced features

## Setup Instructions

### Step 1: Import Custom Connector

1. Go to Power Apps (make.powerapps.com)
2. Select your environment
3. Navigate to **Data** → **Custom Connectors**
4. Click **New custom connector** → **Import an OpenAPI file**
5. Upload `custom-connector/FlowDesk-API-Connector.swagger.json`
6. Configure authentication:
   - **Type:** OAuth 2.0 (if Entra ID configured) OR API Key (development)
   - **Client ID:** Your Entra application client ID
   - **Client Secret:** Store in environment variable
7. Test the connector
8. Create a connection

### Step 2: Import Power Apps Canvas App

1. Download `power-apps/FlowDesk-Employee-App.msapp`
2. Go to Power Apps
3. Click **Apps** → **Import canvas app**
4. Upload the .msapp file
5. Update connections:
   - Connect to FlowDesk custom connector
   - Update any environment-specific variables
6. Publish the app

### Step 3: Import Power Automate Flows

1. Go to Power Automate (make.powerautomate.com)
2. Click **My flows** → **Import** → **Import Package (Legacy)**
3. Upload flow package from `power-automate/flows/`
4. Map connections to your environment
5. Update flow variables:
   - API base URL
   - Approval email recipients
   - Timeout settings
6. Turn on the flows

### Step 4: Configure Approvals

1. Ensure Approvals connector is available in your environment
2. Test approval emails are being received
3. Configure Teams notifications (optional)

## Configuration

### Environment Variables

Set these in Power Apps and Power Automate:

```
API_BASE_URL = https://api.flowdesk.yourcompany.com
ENVIRONMENT = production
```

### Custom Connector Authentication

**For Development:**
- Use API Key authentication
- Generate API key from workflow service
- Store key securely

**For Production:**
- Use OAuth 2.0 with Microsoft Entra ID
- Configure app registration in Azure Portal
- Set redirect URIs
- Grant API permissions

## Testing

### Test Scenarios

1. **Submit Purchase Request**
   - Open Power App
   - Create new purchase request
   - Submit and verify it appears in backend
   - Check manager receives approval

2. **Approve Request**
   - Manager opens approval email/Teams notification
   - Clicks approve
   - Verify backend updates state
   - Check employee receives notification

3. **Reject Request**
   - Manager opens approval
   - Clicks reject with reason
   - Verify rejection recorded
   - Check employee receives rejection notification

## Known Limitations

### Without Microsoft 365 Tenant

If you don't have access to a Microsoft 365 tenant:

1. **Custom Connector:** Can be defined but not tested live
2. **Power Apps:** Can be designed but not published
3. **Power Automate:** Flows can be documented but not run
4. **Approvals:** Cannot test approval emails/Teams integration

**Mitigation:**
- All components are fully documented
- Screenshots and flow diagrams provided
- Backend API works independently
- Can demonstrate API calls via Postman/curl

### Premium Connector Requirements

Some features require premium connectors:
- Microsoft Teams adaptive cards
- Custom connectors (some tiers)
- Premium approvals features

**Mitigation:**
- Standard tier features fully documented
- Premium features clearly marked
- Backend supports both premium and standard flows

## Troubleshooting

### Connection Errors

**Problem:** Power Apps can't connect to API

**Solutions:**
- Verify API base URL is correct and accessible
- Check authentication credentials
- Verify CORS settings allow Power Platform origin
- Check firewall/network restrictions

### Approval Not Triggering

**Problem:** Manager doesn't receive approval request

**Solutions:**
- Verify Approvals connector is properly configured
- Check flow run history for errors
- Verify manager email address is correct
- Check spam/junk folders

### Backend State Mismatch

**Problem:** Power Platform shows different state than backend

**Solutions:**
- Verify flow updates backend after approval decision
- Check API authentication tokens
- Review audit logs in backend
- Verify event publishing is working

## Architecture

```
Power Apps
    ↓ (HTTP)
Custom Connector
    ↓ (REST API)
Workflow Service
    ↓ (Events)
Notification Service
    ↓
Email/Teams
```

## Security

- API authentication required for all calls
- User identity passed to backend for authorization
- Backend enforces permissions (Power Platform is not trusted)
- Sensitive data not stored in Power Platform
- Audit logs track all operations

## Development vs Production

### Development
- Use API Key authentication
- Point to development environment
- Test with sample data
- Mock external services

### Production
- Use OAuth 2.0 with Entra ID
- Point to production API
- Real approval workflows
- Real email/Teams notifications
- Monitoring and alerting enabled

## Support

For issues with Power Platform integration:
1. Check backend API is running (`/health` endpoint)
2. Verify custom connector authentication
3. Review Power Automate flow run history
4. Check backend audit logs for API calls
5. Consult documentation in `docs/power-platform-setup.md`

## License

MIT - See LICENSE in project root
