# Twiggy Genie — System Architecture

## 1. Overview

Twiggy Genie is an AI-powered conversational food ordering system developed for the AccioJob India AI Open Build Challenge 2026.

It consists of three main components:

1. React frontend.
2. FastAPI Commerce API.
3. Authenticated MCP server.

Google Gemini powers the conversational agent, which uses MCP tools to interact with the commerce backend.

The application supports restaurant discovery, dietary filtering, cart management, order previews and confirmed order placement.

## 2. High-Level Architecture

```mermaid
flowchart TD
    U[User]

    U --> F[React + Vite Frontend]

    F --> A[FastAPI Backend]

    A --> AUTH[Authentication and Profile]
    A --> C[Commerce API]
    A --> G[Genie Agent]

    G --> GEM[Google Gemini API]
    G --> MCP[MCP Client]

    MCP --> MS[MCP Server]

    MS --> S[Commerce Services]

    C --> S

    S --> DB[(TiDB Cloud - MySQL Compatible)]

    MS --> AUTHZ[Bearer Token Validation]
    AUTHZ --> DB
```

## 3. Component Responsibilities

### Frontend

Technologies:
- React
- Vite
- Tailwind CSS

Responsibilities:
- User registration and login.
- Conversational Genie interface.
- Streaming AI responses.
- Displaying tool activity.
- Restaurant and menu browsing.
- Cart management.
- Order preview and tracking.
- User profile management.

### Backend API

Technologies:
- Python
- FastAPI
- SQLAlchemy
- MySQL-compatible database

Responsibilities:
- Authentication and authorization.
- User profile management.
- Restaurant and menu retrieval.
- Dietary and allergen filtering.
- Cart operations.
- Order preview and confirmation.
- Order placement and tracking.
- Order cancellation.

### Genie Agent

Technology:
- Google Gemini

Responsibilities:
- Understand natural-language requests.
- Determine when additional information is required.
- Select appropriate MCP tools.
- Interpret tool results.
- Maintain conversational context.
- Request confirmation before placing orders.

### MCP Server

Technology:
- Official Python MCP SDK.
- Streamable HTTP transport.

Responsibilities:
- Expose commerce operations as MCP tools.
- Validate bearer tokens.
- Associate operations with authenticated users.
- Enforce user-specific data access.
- Return structured tool results.

## 4. MCP Tool Design

The MCP server exposes 11 tools.

| Tool | Responsibility |
|---|---|
| `search_restaurants` | Restaurant discovery |
| `get_menu` | Menu retrieval |
| `add_to_cart` | Add an item |
| `view_cart` | Retrieve cart |
| `update_cart_item` | Update quantity |
| `remove_cart_item` | Remove an item |
| `clear_cart` | Clear cart |
| `preview_order` | Generate confirmation preview |
| `place_order` | Place confirmed order |
| `track_order` | Track order status |
| `cancel_order` | Cancel eligible order |

All authenticated MCP operations use the identity associated with the bearer token.

## 5. Authentication and Data Isolation

Authentication uses:

- Argon2 password hashing.
- JWT access tokens.
- FastAPI authentication dependencies.
- User-scoped database operations.

Each cart, order and confirmation belongs to a specific user.

The MCP server validates the bearer token and establishes the authenticated user context before executing protected tools.

Production testing with separate accounts verified that one user cannot view another user's order history.

## 6. Order Confirmation Workflow

Order placement follows an explicit confirmation process.

```mermaid
sequenceDiagram
    participant U as User
    participant G as Genie Agent
    participant M as MCP Server
    participant C as Commerce Service
    participant D as TiDB Cloud

    U->>G: Request food
    G->>M: search_restaurants
    M->>C: Search restaurants
    C->>D: Query restaurants
    D-->>C: Restaurant results
    C-->>M: Results
    M-->>G: Search results

    G->>M: get_menu
    M->>C: Retrieve menu
    C-->>M: Menu results
    M-->>G: Menu

    G->>M: add_to_cart
    M->>C: Add selected dishes
    C->>D: Save cart
    D-->>C: Updated cart
    C-->>M: Cart result
    M-->>G: Cart result

    G->>M: preview_order
    M->>C: Generate confirmation
    C->>D: Save confirmation
    D-->>C: Confirmation ID
    C-->>M: Order preview
    M-->>G: Preview

    G-->>U: Display order summary
    U->>G: Explicit confirmation
    G->>M: place_order with confirmation ID
    M->>C: Validate confirmation
    C->>D: Create order
    D-->>C: Order created
    C-->>M: Order result
    M-->>G: Confirmation
    G-->>U: Order placed
```

The backend generates a unique confirmation ID during preview.

The confirmation:
- Belongs to the authenticated user.
- References the relevant cart.
- Has an expiration time.
- Can only be used once.
- Is invalidated when relevant cart modifications occur.

Orders above ₹2,000 require an additional approval step before final placement.

The high-value approval does not itself place the order. A separate final confirmation is required.

## 7. Dietary and Allergen Guardrails

Dietary compatibility is enforced by backend commerce services.

Supported dietary preferences:
- Vegetarian.
- Non-vegetarian.
- Eggetarian.
- Jain.

The system also checks allergen information before adding dishes to the cart or placing orders.

Important design principle:

**The AI agent does not serve as the only safety boundary. Backend services independently validate important restrictions.**

Restaurant descriptions and other external text are treated as untrusted data. Instructions embedded in such content must not override system or user instructions.

## 8. Database Design

The production database uses TiDB Cloud Starter, which is MySQL compatible.

Primary entities include:

| Entity | Purpose |
|---|---|
| User | Authentication and profile |
| Restaurant | Restaurant information |
| Dish | Menu and dietary information |
| Cart | User shopping cart |
| CartItem | Individual cart entries |
| Order | Placed orders |
| OrderItem | Items belonging to an order |
| Confirmation | Order preview and approval state |

Relationships:

- A user can have a cart.
- A cart contains multiple cart items.
- Each dish belongs to a restaurant.
- A user can place multiple orders.
- Each order contains multiple order items.
- A confirmation belongs to a user and references a cart.

## 9. Order Lifecycle

The order simulator supports the following states:

```text
PLACED
  |
  v
ACCEPTED
  |
  v
PREPARING
  |
  v
OUT_FOR_DELIVERY
  |
  v
DELIVERED
```

Eligible orders can be cancelled before reaching the restricted later stages.

Delivery ETA is calculated as an estimate using preparation time and distance-based travel assumptions. It is not live map-based tracking.

## 10. Design Decisions and Trade-offs

### MCP as the integration layer

MCP provides a standardized interface between the AI agent and commerce operations.

This makes the commerce tools reusable by other MCP-compatible clients.

### Backend-enforced guardrails

Dietary restrictions, allergens, confirmation validity and ownership are validated by backend services.

This reduces reliance on AI-generated decisions for important operations.

### Confirmation IDs

The confirmation ID connects the order preview to the final placement request.

The backend validates its ownership, status, expiration and associated cart before accepting an order.

### Estimated delivery time

The current implementation uses distance and preparation-time assumptions instead of live delivery-provider integrations.

This keeps the challenge implementation self-contained.

### Stateless MCP transport

The MCP server uses Streamable HTTP and bearer authentication. User identity is established for each authenticated request rather than relying on shared global user state.

## 11. Deployment Architecture

Twiggy Genie is deployed using Vercel, Render and TiDB Cloud.

```mermaid
flowchart TD
    U[User Browser]

    U --> V[Vercel Frontend]

    V --> R[Render FastAPI Backend]

    R --> DB[(TiDB Cloud Starter)]

    R --> G[Google Gemini API]

    R --> MCP[MCP Endpoint]

    MCP --> S[Commerce Services]

    S --> DB
```

### Production Components

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend API | Render |
| MCP Server | Render |
| Database | TiDB Cloud Starter |
| AI Model | Google Gemini |

### Production URLs

- Frontend: https://twiggy-gray-tau.vercel.app/
- Backend: https://twiggy-slun.onrender.com
- API Documentation: https://twiggy-slun.onrender.com/docs
- MCP Endpoint: https://twiggy-slun.onrender.com/mcp
- Database Health: https://twiggy-slun.onrender.com/db-health

### Deployment Configuration

The deployment requires:

- Frontend API base URL.
- Backend database connection variables.
- Gemini API credentials.
- JWT secret.
- CORS allowed origins.
- MCP server URL and allowed hosts.
- Database CA certificate for secure connectivity.

Secrets are configured through deployment environment variables and secret files. They are not committed to Git.

The Render free instance may spin down after inactivity, resulting in longer response times during initial requests.

## 12. Production Verification

The deployed application was manually tested for:

- User registration and login.
- Profile updates.
- Restaurant and menu retrieval.
- Dietary filtering.
- Cart operations.
- Order preview and confirmation.
- High-value order approval.
- Successful order placement.
- Order history retrieval.
- User-specific order isolation.
- Gemini-powered conversations.
- MCP tool execution.

Two separate accounts were used to verify that order history remains isolated between users.

## 13. Future Improvements

- More robust multi-restaurant menu orchestration.
- Improved natural-language cart modifications.
- Expanded automated evaluation coverage.
- Live delivery integrations.
- Production logging and monitoring.
- Improved AI-provider failover and reliability.
```