# Twiggy Genie 🍽️

**An AI-powered conversational food ordering assistant built with React, FastAPI, MySQL, Google Gemini and the Model Context Protocol (MCP).**

Twiggy Genie allows users to order food through natural language conversations. Users can discover restaurants, explore menus, specify dietary preferences, manage carts, preview orders and place orders with explicit confirmation.

The application combines an AI agent with an authenticated MCP server, allowing AI assistants to interact with restaurant and ordering services through structured tools.

Developed as part of the **AccioJob India AI Open Build Challenge – 2026**.

---

## Project Status

**Core application implemented | Deployment preparation in progress**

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
- High-value order confirmation flow.
- Order placement, tracking and cancellation.
- User-specific cart and order isolation.
- Authenticated MCP server with 11 tools.
- Gemini-powered conversational ordering agent.
- Streaming AI responses and visible tool activity.
- Natural-language cart management.
- Evaluation framework with sample ordering scenarios.

### Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Styling | Tailwind CSS |
| Backend | Python, FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Hashing | Argon2 |
| AI Model | Google Gemini |
| Tool Integration | Model Context Protocol |
| MCP Transport | Streamable HTTP |

---

## Architecture Overview

Twiggy Genie consists of three primary components:

1. **Commerce API:** Handles authentication, restaurants, menus, carts and orders.
2. **MCP Server:** Exposes authenticated commerce operations as structured tools.
3. **Genie Web Application:** Provides the conversational interface and communicates with the AI agent.

See [ARCHITECTURE.md](ARCHITECTURE.md) for the detailed architecture, data model and design decisions.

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
│   │   ├── services/
│   │   ├── database.py
│   │   ├── main.py
│   │   └── mcp_server.py
│   │
│   ├── evaluations/
│   ├── tests/
│   ├── import_data.py
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
│
├── dataset/
│   ├── restaurants.csv
│   └── dishes.csv
│
├── evaluations/
│   ├── README.md
│   ├── run_evaluations.py
│   └── test_cases.json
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
git clone <your-repository-url>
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

Never commit `.env` or expose API keys.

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

Evaluation results and methodology are documented in the `evaluations/` directory.

---

## Deployment

Deployment targets:

| Component | Platform |
|---|---|
| Frontend | Vercel |
| Backend and MCP server | Render |
| Database | MySQL hosting provider |

Live application: **Pending deployment**

Backend URL: **Pending deployment**

MCP endpoint: **Pending deployment**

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