# Twiggy Genie 🍽️

**An AI-powered conversational food ordering assistant built with React, FastAPI, MySQL, Google Gemini and the Model Context Protocol (MCP).**

Twiggy Genie allows users to order food through natural-language conversations. Users can discover restaurants, explore menus, specify dietary preferences, manage carts, preview orders and place orders with explicit confirmation.

The application combines an AI agent with an authenticated MCP server, allowing AI assistants to interact with restaurant and ordering services through structured tools.

Developed as part of the **AccioJob India AI Open Build Challenge – 2026**.

---

## Project Status

**Core application implemented | Deployed | Production tested**

### Live Application

- **Frontend:** https://twiggy-gray-tau.vercel.app/
- **Backend:** https://twiggy-slun.onrender.com
- **API Documentation:** https://twiggy-slun.onrender.com/docs
- **MCP Endpoint:** https://twiggy-slun.onrender.com/mcp
- **Database Health:** https://twiggy-slun.onrender.com/db-health

### Implemented Features

- User registration and login.
- JWT-based authentication and Argon2 password hashing.
- User profiles with dietary preferences, allergens, city and budget.
- Restaurant discovery with cuisine, rating and availability filters.
- Restaurant menus with dish details, prices and ratings.
- Vegetarian, non-vegetarian, eggetarian and Jain dietary filtering.
- Allergen-aware dish filtering.
- Cart creation and management.
- Add, update and remove cart items.
- Order preview with itemized pricing and estimated delivery time.
- Explicit order confirmation before placement.
- Two-step approval for high-value orders exceeding ₹2,000.
- Order placement, tracking and cancellation.
- User-specific cart and order isolation.
- Authenticated MCP server with 11 tools.
- Gemini-powered conversational ordering agent.
- Streaming AI responses and visible tool activity.
- Natural-language cart management.
- Evaluation framework with sample ordering scenarios.

---

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | TiDB Cloud (MySQL compatible) |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Hashing | Argon2 |
| AI Model | Google Gemini |
| Tool Integration | Model Context Protocol |
| MCP Transport | Streamable HTTP |
| Frontend Deployment | Vercel |
| Backend Deployment | Render |

---

## Architecture Overview

Twiggy Genie consists of three primary components:

1. **Commerce API:** Handles authentication, restaurants, menus, carts and orders.
2. **MCP Server:** Exposes authenticated commerce operations as structured tools.
3. **Genie Web Application:** Provides the conversational interface and communicates with the AI agent.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the detailed architecture, data model, order flow and design decisions.

---

## MCP Tools

The MCP server exposes the following tools:

| Tool | Purpose |
|---|---|
| `search_restaurants` | Search restaurants using available filters |
| `get_menu` | Retrieve restaurant menus |
| `add_to_cart` | Add dishes to the cart |
| `view_cart` | View current cart contents |
| `update_cart_item` | Change item quantities |
| `remove_cart_item` | Remove individual cart items |
| `clear_cart` | Empty the cart |
| `preview_order` | Generate an order preview |
| `place_order` | Place an order after confirmation |
| `track_order` | Retrieve order status |
| `cancel_order` | Cancel an eligible order |

MCP requests use bearer-token authentication and enforce user-specific access.

The MCP server uses Streamable HTTP transport and is designed to work with MCP-compatible clients.

---

## AI Agent and Safety

Genie uses Google Gemini for natural-language understanding and tool selection.

The agent supports:

- Natural-language food discovery and ordering.
- Multi-turn conversations.
- Restaurant and menu searches.
- Cart modifications through MCP tools.
- Order previews before placement.
- Explicit confirmation before placing orders.
- Dietary and allergen restrictions.
- High-value order confirmation.
- Protection against untrusted instructions embedded in restaurant data.

The backend independently validates important ordering constraints rather than relying exclusively on the AI agent.

Orders exceeding ₹2,000 require an additional approval step before final order confirmation.

---

## Dataset

Twiggy Genie uses a structured restaurant and dish dataset containing:

- 120 restaurants.
- 3,000 dishes.
- Six supported cities.
- Restaurant names, cuisines, ratings, locations and operating hours.
- Dish prices, preparation times, ratings and dietary classifications.
- Allergen information and Jain-friendly attributes.

The dataset supports restaurant discovery, menu filtering and order processing.

---

## Project Structure

```text
Twiggy/
│
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── routers/
│   │   │   ├── auth.py
│   │   │   ├── chat.py
│   │   │   ├── commerce.py
│   │   │   └── eval.py
│   │   ├── services/
│   │   │   ├── agent.py
│   │   │   ├── commerce.py
│   │   │   ├── security.py
│   │   │   └── auth_dependencies.py
│   │   ├── database.py
│   │   ├── main.py
│   │   └── mcp_server.py
│   │
│   ├── requirements.txt
│   ├── import_data.py
│   ├── fix_allergens.py
│   └── test_security.py
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
│
├── dataset/
│
├── evaluations/
│   ├── run_evaluations.py
│   ├── test_cases.json
│   └── results.json
│
├── ARCHITECTURE.md
├── README.md
├── .env.example
└── .gitignore
```

---

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/shawarma-bro/Twiggy.git
cd Twiggy
```

### 2. Create a Python virtual environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
venv\Scripts\Activate
```

### 3. Install backend dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE twiggy_genie;
```

### 5. Configure environment variables

Create a `.env` file in the project root using `.env.example`.

Configure:

- MySQL connection details.
- A secure JWT secret.
- Google Gemini API keys.
- Gemini model configuration.
- MCP server URL.
- Other application settings required by the backend.

Never commit `.env` or expose API keys, passwords or certificates.

### 6. Import the dataset

```powershell
cd backend
python import_data.py
```

### 7. Start the backend

From the backend directory:

```powershell
uvicorn app.main:app --reload
```

Backend:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### 8. Start the frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Configure `VITE_API_BASE_URL` in the frontend environment to point to the backend URL.

Open the Vite development URL shown in the terminal.

---

## Evaluation

The project includes an evaluation framework covering:

- Restaurant discovery.
- Menu retrieval.
- Dietary restrictions.
- Allergen protection.
- Cart operations.
- Order preview and confirmation.
- Delivery ETA constraints.
- Ambiguous user requests.
- Order tracking.

The evaluation runner is available at:

```text
evaluations/run_evaluations.py
```

Run it from the project root:

```bash
python evaluations/run_evaluations.py
```

### Latest Recorded Evaluation

| Metric | Result |
|---|---:|
| Total test cases | 30 |
| Automated tests passed | 21 |
| Automated success rate | 70% |
| Average latency | 0.019 seconds |
| Average tool calls | 3.47 |
| Recorded constraint violations | 0 |

Several initially failed cases were subsequently investigated through manual testing. Some involved strict evaluator expectations, broad multi-tool requests or AI service availability.

The automated evaluation score is reported separately from manual production verification.

---

## Production Verification

The deployed application was manually tested using separate user accounts.

Verified workflows include:

- User registration, login and profile updates.
- Restaurant discovery and menu retrieval.
- Dietary filtering and menu exploration.
- Natural-language restaurant and dish searches.
- Cart addition, quantity updates, removal and clearing.
- Order preview and confirmation.
- High-value order approval flow.
- Successful order placement.
- Order history retrieval.
- Independent cart and order data across separate accounts.
- Gemini-powered responses and MCP tool execution.

A production order was successfully placed and verified in order history. A separate account was also used to verify that one user's orders were not visible to another user.

---

## Deployment

Twiggy Genie is deployed using the following services:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend API and MCP Server | Render |
| Database | TiDB Cloud Starter |
| AI Model | Google Gemini |

### Production URLs

- **Application:** https://twiggy-gray-tau.vercel.app/
- **Backend:** https://twiggy-slun.onrender.com
- **API Documentation:** https://twiggy-slun.onrender.com/docs
- **MCP Endpoint:** https://twiggy-slun.onrender.com/mcp

The frontend communicates with the backend using `VITE_API_BASE_URL`.

The backend uses environment variables and secret files for database connectivity, authentication, Gemini API access, CORS and MCP configuration.

Database credentials, API keys, JWT secrets and certificates are not stored in the public repository.

**Deployment note:** The backend uses Render's free instance, which may spin down after inactivity. Initial requests after a period of inactivity can take longer while the service wakes up.

---

## AI Usage Disclosure

AI development tools were used to assist with implementation, debugging, code review, documentation and testing.

The project was developed iteratively, with manual testing and verification of application behaviour.

---

## Future Improvements

- Improve multi-restaurant menu discovery.
- Improve natural-language cart modification.
- Expand automated evaluation coverage.
- Improve AI service reliability and error handling.
- Add production monitoring and observability.

---

## Challenge

Built for the **AccioJob India AI Open Build Challenge 2026**.

**GitHub Repository:** https://github.com/shawarma-bro/Twiggy

**Live Application:** https://twiggy-gray-tau.vercel.app/
```