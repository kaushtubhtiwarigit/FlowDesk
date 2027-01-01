# Pull Request

## Description

<!-- Provide a brief description of your changes -->

## Type of Change

- [ ] 🐛 Bug fix (non-breaking change which fixes an issue)
- [ ] ✨ New feature (non-breaking change which adds functionality)
- [ ] 💥 Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] 📝 Documentation update
- [ ] ♻️ Refactoring (no functional changes)
- [ ] 🎨 Style/UI update
- [ ] ⚡ Performance improvement
- [ ] ✅ Test update
- [ ] 🔧 Configuration change
- [ ] 🏗️ Infrastructure/build change

## Related Issues

<!-- Link to related issues -->
Closes #(issue number)

## Changes Made

<!-- List the main changes -->
- 
- 
- 

## Testing

### How Has This Been Tested?

<!-- Describe the tests you ran -->
- [ ] Unit tests
- [ ] Integration tests
- [ ] E2E tests
- [ ] Manual testing

### Test Coverage

- [ ] Added tests that prove my fix is effective or that my feature works
- [ ] Existing tests pass locally with my changes
- [ ] Test coverage has not decreased

### Test Commands Run

```bash
# Example
pytest services/workflow-service/tests/
npm test
```

## Screenshots (if applicable)

<!-- Add screenshots for UI changes -->

## Checklist

### Code Quality

- [ ] My code follows the project's style guidelines
- [ ] I have performed a self-review of my own code
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] My changes generate no new warnings or errors
- [ ] I have removed any debug logging or console.log statements

### Documentation

- [ ] I have updated the documentation accordingly
- [ ] I have updated the API documentation if endpoints changed
- [ ] I have updated the README if setup instructions changed
- [ ] I have added docstrings/JSDoc comments to new functions

### Database Changes

- [ ] I have created and tested Alembic migrations if database schema changed
- [ ] Migrations are reversible (can be rolled back)
- [ ] I have documented any manual migration steps required

### Backend Changes (if applicable)

- [ ] OpenAPI documentation is up to date
- [ ] New endpoints have proper authentication/authorization
- [ ] Input validation is implemented (Pydantic schemas)
- [ ] Error handling is comprehensive
- [ ] Logging is appropriate (no sensitive data in logs)
- [ ] New environment variables are documented in .env.example

### Frontend Changes (if applicable)

- [ ] TypeScript types are properly defined
- [ ] Components are properly typed
- [ ] Error states are handled
- [ ] Loading states are handled
- [ ] Empty states are handled
- [ ] UI is responsive (mobile, tablet, desktop)

### Security

- [ ] I have checked for security vulnerabilities
- [ ] No secrets or credentials are committed
- [ ] Authentication/authorization is properly implemented
- [ ] Input validation prevents injection attacks
- [ ] Sensitive data is not logged

### Monitoring

- [ ] I have added appropriate metrics/logging
- [ ] Error tracking is in place
- [ ] Performance impact has been considered

### Breaking Changes

- [ ] I have documented all breaking changes
- [ ] Migration guide is provided if needed
- [ ] Backward compatibility is maintained where possible

## Deployment Notes

<!-- Any special deployment considerations -->

### Pre-deployment Steps

- [ ] No pre-deployment steps required
- [ ] Environment variables need to be updated
- [ ] Database migrations need to be run
- [ ] Other: _______________

### Post-deployment Verification

<!-- How to verify the deployment was successful -->
- 
- 

## Rollback Plan

<!-- How to rollback if something goes wrong -->

## Additional Context

<!-- Any other information reviewers should know -->

---

## For Reviewers

### Focus Areas

<!-- What should reviewers pay special attention to? -->
- 
- 

### Questions for Reviewers

<!-- Any specific questions or concerns? -->
- 
- 

---

**Reviewer Checklist**

- [ ] Code changes are clear and well-structured
- [ ] Tests are comprehensive and pass
- [ ] Documentation is updated
- [ ] Security considerations are addressed
- [ ] Performance impact is acceptable
- [ ] Breaking changes are justified and documented
