# Twiggy Genie 🍔

**An AI-powered food ordering assistant built with FastAPI, React, MySQL, and the Model Context Protocol (MCP).**

Twiggy Genie aims to make food ordering conversational. Users will be able to describe what they want in natural language, discover suitable restaurants and dishes, manage their carts, preview orders, and place orders with explicit confirmation.

The project is being developed as part of the AccioJob India AI Open Build Challenge.

## Project Status

🚧 **Under Development**

### Implemented
- FastAPI backend setup.
- MySQL database integration using SQLAlchemy.
- Restaurant and dish dataset imported into MySQL.
- Allergen data parsing and correction.
- User registration and login.
- Password hashing using Argon2.
- JWT-based authentication.
- Protected user profile retrieval.
- User profile updates.
- Evaluation token endpoint for automated testing.

### Planned
- Restaurant discovery and menu APIs.
- Diet and allergen-aware dish filtering.
- Cart management and order processing.
- Order preview and confirmation workflow.
- MCP server with authenticated tools.
- Gemini-powered conversational ordering agent.
- React-based chat interface.
- Evaluation framework and deployment.

## Tech Stack

| Component | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | Python, FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Hashing | Argon2 |
| AI Model | Google Gemini |
| Tool Integration | Model Context Protocol (MCP) |
| Styling | Tailwind CSS |

## Dataset

The project includes a restaurant and dish dataset containing:

- 120 restaurants.
- 3,000 dishes.
- Restaurant information such as city, cuisine, rating, and operating hours.
- Dish information such as price, preparation time, dietary classification, spice level, and allergens.

Supported dietary classifications include vegetarian, non-vegetarian, and egg-based dishes. Jain-friendly information and allergen details are also included.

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
│   │   └── main.py
│   │
│   ├── import_data.py
│   ├── fix_allergens.py
│   └── requirements.txt
│
├── frontend/
├── dataset/
│   ├── restaurants.csv
│   └── dishes.csv
│
├── evaluations/
├── .env
├── .env.example
├── .gitignore
└── README.md
```

## Local Setup

### 1. Clone the repository

```bash
git clone <your-repository-url>
cd Twiggy
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
venv\Scripts\Activate
```

### 3. Install dependencies

```bash
pip install -r backend/requirements.txt
```

### 4. Configure MySQL

Create the database:

```sql
CREATE DATABASE twiggy_genie;
```

### 5. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Update the MySQL credentials and generate a secure JWT secret.

### 6. Import the dataset

From the backend directory:

```bash
cd backend
python import_data.py
```

Run the allergen correction script only if required for an existing imported dataset:

```bash
python fix_allergens.py
```

### 7. Start the backend

From the backend directory:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

## Current API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome endpoint |
| GET | `/health` | Backend health check |
| GET | `/db-health` | Database connectivity check |
| POST | `/api/auth/register` | Register a new user |
| POST