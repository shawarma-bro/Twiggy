# Twiggy Genie 🍽️

**An AI-powered conversational food ordering assistant built with React, FastAPI, TiDB Cloud, Google Gemini and the Model Context Protocol (MCP).**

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

---

## Implemented Features

### Authentication and User Profiles
- User registration and login.
- JWT-based authentication.
- Argon2 password hashing.
- User profiles with dietary preferences, allergens, city and budget.
- User-specific cart and order isolation.

### Restaurant and Menu Discovery
- Restaurant discovery by city.
- Cuisine, rating and availability filters.
- Menu retrieval with dish details, prices and ratings.
- Vegetarian, non-vegetarian, eggetarian and Jain dietary filtering.
- Allergen-aware dish filtering.

### Cart and Ordering
- Cart creation and management.
- Add, update and remove cart items.
- Order preview with itemized pricing.
- Estimated delivery time calculation.
- Explicit confirmation before order placement.
- Two-step approval for orders exceeding ₹2,000.
- Order placement, tracking and cancellation.

### AI and MCP Integration
- Gemini-powered conversational ordering agent.
- Authenticated MCP server with 11 tools.
- Streamable HTTP transport.
- Streaming AI responses.
- Visible tool activity in the chat interface.
- Natural-language cart management.
- Multi-turn conversations and clarification.
- Protection against untrusted instructions embedded in restaurant data.

### Evaluation
- Automated evaluation framework with 30 sample scenarios.
- Dietary and allergen safety checks.
- Restaurant and menu discovery tests.
- Cart and order workflow tests.
- Manual production verification.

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
| MCP SDK | Official Python MCP SDK |
| MCP Transport | Streamable HTTP |
| Frontend Deployment | Vercel |
| Backend Deployment | Render |

---

## Architecture Overview

Twiggy Genie consists of three primary components:

1. **Commerce API:** Handles authentication, restaurants, menus, carts and orders.
2. **MCP Server:** Exposes authenticated commerce operations as structured tools.
3. **Genie Web Application:** Provides the conversational interface and communicates with the AI agent.

Google Gemini interprets user requests and selects appropriate MCP tools. The MCP server communicates with backend commerce services, which perform the actual operations and enforce important business rules.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the detailed architecture diagrams, data model, order workflow and design decisions.

---

## MCP Tools

The MCP server exposes the following 11 tools:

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
- High-value order approval.
- Protection against untrusted instructions embedded in restaurant data.

### Backend-Enforced Guardrails

The backend independently validates important ordering constraints rather than relying exclusively on the AI agent.

Important checks include:

- Dietary compatibility.
- Allergen restrictions.
- Restaurant availability.
- User ownership of carts and orders.
- Confirmation ID ownership and expiration.
- Confirmation validity before order placement.
- High-value order approval.

Orders exceeding ₹2,000 require an additional approval step before final order confirmation.

---

## Dataset

Twiggy Genie uses a structured restaurant and dish dataset containing:

- **120 restaurants**
- **3,000 dishes**
- **6 supported cities**

The dataset includes:

- Restaurant names, cuisines, ratings and locations.
- Restaurant operating hours and availability.
- Dish prices and preparation times.
- Dish ratings and dietary classifications.
- Allergen information.
- Jain-friendly attributes.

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
│   │   │
│   │   ├── services/
│   │   │   ├── agent.py
│   │   │   ├── commerce.py
│   │   │   ├── security.py
│   │   │   └── auth_dependencies.py
│   │   │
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
│   └── run_evaluations.py
│
├── ARCHITECTURE.md
├── README.md
├── .env.example
└── .gitignore
```

---

## Local Setup

### Prerequisites

- Python 3.10 or later.
- Node.js and npm.
- MySQL-compatible database.
- Google Gemini API key.

### 1. Clone the Repository

```bash
git clone https://github.com/shawarma-bro/Twiggy.git
cd Twiggy
```

### 2. Create a Python Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```powershell
venv\Scripts\Activate
```

### 3. Install Backend Dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure the Database

Create the application database:

```sql
CREATE DATABASE twiggy_genie;
```

### 5. Configure Environment Variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure the required values:

- MySQL connection details.
- A secure JWT secret.
- Google Gemini API keys.
- Gemini model configuration.
- MCP server URL and allowed hosts.
- CORS configuration.
- Other application settings required by the backend.

Never commit `.env` or expose API keys, passwords or certificates.

### 6. Import the Dataset

From the project root:

```powershell
cd backend
python import_data.py
```

### 7. Start the Backend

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

### 8. Start the Frontend

Open another terminal:

```powershell
cd frontend
npm install
npm run dev
```

Configure `VITE_API_BASE_URL` in the frontend environment to point to the backend URL.

Open the Vite development URL displayed in the terminal.

---

## Evaluator Access

The live application supports self-service account registration.

To explore the application:

1. Open the [Twiggy Genie live application](https://twiggy-gray-tau.vercel.app/).
2. Select Sign Up and create an account.
3. Log in using the registered credentials.
4. Open Profile and configure your city, dietary preference, allergens and budget.
5. Navigate to Restaurants to explore restaurants and menus.
6. Open Genie to try natural-language food discovery and ordering.
7. Use the cart and order preview to explore the confirmation workflow.

Each account has its own cart and order history.

No personal account credentials are required to evaluate the application.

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

Evaluation runner:

```text
evaluations/run_evaluations.py
```

Run from the project root:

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

Several initially failed cases were subsequently investigated through manual testing.

The investigation identified cases involving strict evaluator expectations, broad multi-tool requests and AI service availability. Some of these scenarios passed when tested with more explicit instructions or smaller requests.

The automated evaluation score is reported separately from manual production verification. Manual testing does not change the recorded automated score.

---

## Production Verification

The deployed application was manually tested using separate user accounts.

Verified workflows include:

- User registration and login.
- Profile updates.
- Restaurant discovery and menu retrieval.
- Dietary filtering and menu exploration.
- Natural-language restaurant and dish searches.
- Cart addition, quantity updates, removal and clearing.
- Order preview and confirmation.
- High-value order approval.
- Successful order placement.
- Order history retrieval.
- Independent cart and order data across separate accounts.
- Gemini-powered responses and MCP tool execution.

A production order was successfully placed and verified in order history.

A separate account was also used to verify that one user's order history was not visible to another user.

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
- **Database Health:** https://twiggy-slun.onrender.com/db-health

The frontend communicates with the backend using `VITE_API_BASE_URL`.

The backend uses environment variables and secret files for database connectivity, authentication, Gemini API access, CORS and MCP configuration.

Database credentials, API keys, JWT secrets and certificates are not stored in the public repository.

**Deployment note:** The backend uses Render's free instance, which may spin down after inactivity. Initial requests after a period of inactivity can take longer while the service wakes up.

---

## AI Usage Log

AI development tools were used during the development process for assistance with implementation, debugging, code review, documentation and testing.

| AI Tool | Usage |
|---|---|
| ChatGPT | Project planning, architecture discussions, implementation guidance, code explanations, debugging, evaluation analysis and documentation. |
| Claude / Claude Code | Code review, targeted implementation assistance, debugging and code improvements. |
| Google Gemini API | Runtime conversational agent, natural-language understanding and MCP tool selection within Twiggy Genie. |

### Development Approach

- AI suggestions were reviewed and integrated during development.
- Implementation decisions were checked against the challenge requirements.
- Code and application workflows were manually tested.
- Evaluation failures were investigated to identify issues and improve behaviour.
- The final implementation was tested against the deployed application.

AI tools assisted development, while the application architecture, integration decisions and testing workflow were reviewed throughout the project.

---

## Future Improvements

- Improve multi-restaurant menu orchestration.
- Improve natural-language cart modifications.
- Expand automated evaluation coverage.
- Improve AI service reliability and error handling.
- Add production monitoring and observability.
- Explore live delivery integrations.

---

## Challenge

Built for the **AccioJob India AI Open Build Challenge 2026**.

**GitHub Repository:** https://github.com/shawarma-bro/Twiggy

**Live Application:** https://twiggy-gray-tau.vercel.app/