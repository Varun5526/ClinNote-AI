# ClinNote Guardian

**ClinNote Guardian** is a two-agent AI clinical intelligence system that generates structured SOAP notes with deterministic safety guardrails. It seamlessly connects a Fast API backend, a Next.js frontend, and a PostgreSQL database to construct a real-time clinical dashboard. 

## System Architecture

```mermaid
graph LR
    A["Patient ID\n(Next.js)"] --> B["Agent 1\nContext Builder\n(FastAPI)"]
    B --> C["Safety Rule Engine\n(Deterministic checks)"]
    C --> D["Agent 2\nClinical Reasoner\n(Gemini 2.5 Flash)"]
    D --> E["Validator\n(Self-Reflection)"]
    E -->|"Pass"| F["Dashboard\n(Next.js SSE)"]
    E -->|"Fail (≤2 retries)"| D
```

## Features

- **Deterministic Safety Rules:** Checks for Beers Criteria (Cat 1-3), Drug-Drug Interactions (DDI), and Renal Dosing (eGFR thresholds) before running LLMs.
- **Two-Agent Pipeline (LangGraph-inspired):** 
  - *Agent 1*: Retrieves patient SQL records and formats as a FHIR R4 Bundle.
  - *Agent 2*: Employs Gemini 2.5 Flash (or mock fallback) for clinical reasoning.
- **Self-Reflective Validator:** Scans the AI output for hallucinated medications or missing allergies.
- **SSE Streaming UI:** Real-time visibility into the pipeline state via Next.js components.
- **Clinical Dashboard:** Includes HbA1c charts, interactive SOAP views, medication reconciliation flags, and export-to-PDF functions.

## Directory Structure

```
ClinNote Guardian Target Directory/
├── backend/                  # FastAPI & AI agents
│   ├── app/                  # Main server logic, DB models, agents
│   ├── requirements.txt      # Python dependencies (psycopg3 config)
│   └── .env.example          # Environment variable template
├── frontend/                 # Next.js UI Application
│   ├── src/                  # React components and dashboard pages
│   └── package.json          # Node dependencies
└── docker-compose.yml        # Local PostgreSQL 15 & pgAdmin infrastructure
```

## Tech Stack

- **Frontend:** Next.js 16 (App Router), React, Recharts (visualizations), CSS Modules (Custom glassmorphic design)
- **Backend:** Python + FastAPI, SQLAlchemy (psycopg3 driver), SSE-Starlette
- **AI / LLMs:** Google Generative AI (Gemini 2.5 Flash SDK) & LangGraph state concepts
- **Database:** PostgreSQL 15 (deployed via Docker Compose)

## Setup and Installation

### 1. Database (Docker)

```bash
# From the project root, spin up PostgreSQL and pgAdmin
docker compose up -d
```
*(The database runs on port 5433 to avoid local port-binding conflicts).*

### 2. Backend API Setup

```bash
cd backend
python -m venv venv
.\venv\Scripts\activate   # Or source venv/bin/activate on Mac/Linux
pip install -r requirements.txt

# Create a local .env based on .env.example
# Ensure you add your GEMINI_API_KEY!
cp .env.example .env

# Seed the database with 5 demo patients
python -m app.db.seed

# Start the FastAPI server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```
> **Note on LLM:** Add your `GEMINI_API_KEY` to `backend/.env`. Without it, the backend safely falls back to deterministic mock generations.

### 3. Frontend UI Setup

```bash
cd frontend
npm install

# Start the development server (runs on port 3001)
npm run dev -- -p 3001
```

## Demo Patients

You can search and run the pipeline on these seeded test patients:

| ID | Name | Age | Key Risk Profile |
|----|------|-----|------------------|
| **P123** | Ramesh Kumar | 69 | T2 Diabetes, HTN, Beers list criteria (Diazepam) |
| **P124** | Lakshmi Devi | 74 | CKD Stage 3, Severe renal dosing alerts |
| **P125** | Arjun Patel | 42 | Anxiety / Depression, Severe SSRI-MAOI interaction |
| **P126** | Priya Sharma | 55 | Asthma, Asthma vs. Beta-blocker contraindication |
| **P127** | Rajesh Mehta | 81 | Dementia, Falls, Multi-risk anticholinergic use |

---
*Built with ❤️ for rapid prototyping and robust clinical safety testing.*
