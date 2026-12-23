# TechStore React frontend

React + TypeScript + Vite frontend for the existing TechStore FastAPI backend.

## Run locally

1. Start PostgreSQL and the existing FastAPI app from the project root using your normal backend command (commonly `uvicorn backend.app.main:app --reload --port 8000`).
2. In this directory run:

```bash
npm install
npm run dev
```

3. Open http://localhost:5173. Vite proxies `/api/*` to `http://127.0.0.1:8000/*` in development. No backend CORS change is needed for this local setup.

If the backend is hosted elsewhere, create `.env` in this directory with `VITE_API_BASE_URL=https://your-api-host` (without a trailing slash), and configure backend CORS/reverse-proxy rules for the deployed frontend origin.

## Included

- Register, login, current-user bootstrap, logout and rotating refresh-token retry.
- Customer product catalogue, cart, checkout, orders, mock payment initiation, shipment creation/tracking and AI conversations.
- Admin-only product/category/inventory views and mutations where supported by the existing API.
- Support/admin agent logs and shipment update screens.
- Protected routes keyed to the `role` returned by `GET /auth/me`.

## Backend contract notes

- Registration schema: `username`, `email`, `phone_number`, `password`. Public registration creates a customer; the frontend does not let users self-assign staff/admin roles.
- Login returns `access_token`, `refresh_token`, `token_type`; `/auth/me` returns the user and role.
- Conversation messages are sent to `/conversations/{id}/messages`; the backend runs the existing orchestration and returns `customer_message` and `assistant_message`.
- Customer payment is the mock flow only. The UI does not connect a real payment gateway.
- Existing backend list endpoints for orders, payments and shipments are scoped to the current user. The support/admin shipment screen can update shipments exposed by the current `/shipments/` endpoint; this backend does not currently expose an all-customers shipment listing route. Product/category/inventory writes are admin-only. Agent logs and shipment updates are support/admin.

## Important

This is an integration implementation based on the route definitions and Pydantic schemas in the supplied project archive. The backend was not changed. A successful frontend production build and live API behaviour still need to be verified in the user's local environment against their `.env`, database contents, running Ollama/RAG services and actual API responses.
