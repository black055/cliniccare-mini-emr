# ClinicCare Mini EMR

A small web app for clinic doctors to record consultation notes. A doctor logs in,
picks or adds a patient, tags the visit with ICD-10 diagnosis codes, writes the note,
and can then browse all past notes or search them by patient name or MRN, diagnosis codes, or both.

## Stack

- **Backend:** FastAPI, SQLAlchemy, Pydantic, JWT authentication
- **Database:** PostgreSQL 17 in Docker, seeded with 100 ICD-10 codes and three doctor accounts
- **Frontend:** Nuxt 3 (single-page app), Nuxt UI 3, Tailwind CSS 4, TypeScript

## Prerequisites

- Docker with Docker Compose
- Python 3.11 or newer
- Node.js 20.19+ or 22.12+, with npm

## Run it

1. Create the environment file at the repo root. If port 5432 is already in use on
   your machine, change `POSTGRES_PORT` and the port in `DATABASE_URL` to a free one.

   ```bash
   cp .env.example .env
   ```

2. Start the database:

   ```bash
   docker compose up -d --wait
   ```

3. Start the API on port 8000:

   ```bash
   cd backend
   python3 -m venv .venv
   .venv/bin/pip install -r requirements.txt
   .venv/bin/uvicorn app.main:app --port 8000
   ```

4. In a second terminal, start the frontend on port 3000:

   ```bash
   cd frontend
   npm install
   npm run dev
   ```

5. Open http://localhost:3000 and log in.

The frontend calls the API at `http://localhost:8000` by default. To use another
address, copy `frontend/.env.example` to `frontend/.env` and change `NUXT_PUBLIC_API_BASE`.

## Demo accounts

| Username | Password    |
|----------|-------------|
| `dr.tan` | `clinic123` |
| `dr.lim` | `clinic123` |
| `vinhvo` | `clinic123` |

## API docs

With the API running, interactive docs are at http://localhost:8000/docs.

## Run the tests

The backend tests use the database from step 2, so start it first. Each test
runs inside a transaction that is rolled back, so your data is not changed.
Postgres does not roll back used ids, though, so after a test run the next
new patient's MRN skips a few numbers.

```bash
cd backend
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pytest
```

## Reset the database

This deletes all patients and notes. The diagnosis codes and doctor accounts are
loaded again on the next start.

```bash
docker compose down -v
docker compose up -d --wait
```
