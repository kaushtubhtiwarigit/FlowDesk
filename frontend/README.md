# FlowDesk Management Dashboard

React + TypeScript dashboard for managers, finance users, and administrators.

## Features

- Role-based dashboard views
- Pending approvals management
- Request detail views
- Approve/reject workflows
- Analytics and reporting
- User and department management (Admin)
- Responsive design

## Tech Stack

- React 18
- TypeScript
- Vite
- TailwindCSS
- React Router
- TanStack Query (React Query)
- Zustand (State Management)
- Axios (HTTP Client)

## Quick Start

```bash
# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Type check
npm run type-check

# Lint
npm run lint
```

## Project Structure

```
src/
├── api/            # API client and endpoints
├── components/     # React components
│   ├── common/     # Reusable components
│   └── layout/     # Layout components
├── pages/          # Page components
├── hooks/          # Custom React hooks
├── context/        # React context providers
├── types/          # TypeScript types
└── utils/          # Utility functions
```

## Environment Variables

Create `.env.local`:

```
VITE_API_BASE_URL=http://localhost:8000
```

## Development

The app runs on http://localhost:5173 by default.

API requests are proxied to the backend service.

## Testing

- Unit tests: Vitest + React Testing Library
- Coverage target: 80%

## License

MIT - See LICENSE in project root
