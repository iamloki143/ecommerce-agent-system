# TechStore React storefront

This React + TypeScript + Vite frontend connects to the existing TechStore FastAPI backend.
It does not implement business logic or AI orchestration in the browser.

## Start

From the project root:
```bash
source .venv/bin/activate
uvicorn backend.app.main:app --reload --port 8000
```

In another terminal:
```bash
cd frontend/react
npm install
npm run dev
```
Open http://localhost:5173

The Vite proxy forwards `/api/*` to `http://localhost:8000/*`. The frontend Axios client uses `/api` by default. Set `VITE_API_BASE_URL` only if you are using a different API base URL.

## Storefront experience
- Home is a product-first marketplace page: product catalogue, category filters, search, add-to-cart, shortcuts to orders/profile/cart.
- Header contains search, orders, cart and account menu.
- Profile page shows the authenticated user's profile fields returned by `/auth/me`.
- Customer pages include cart, orders, mock payments, shipments and AI support.
- Admin/support operations are kept behind the existing role-aware route guards.

## Role handling
The API remains the source of truth for authorization. The UI hides role-specific operation links, while protected routes and backend dependencies enforce access. Roles: `customer`, `support`, `admin`.

## Backend integration notes
- Product/category/cart/order/payment/shipment/conversation APIs are called directly through `src/api.ts`.
- AI messages are sent only to `/conversations/{conversation_id}/messages`; no direct Ollama calls are made from React.
- The backend's shipment list is scoped according to its existing endpoint behaviour; this frontend does not invent a global shipment feed.
- Mock payment only; no live payment provider is connected.
