# HealthTrack - Patient Symptom Tracker

A small full-stack app where a patient logs symptoms (description + severity 1-10), sees their history in a table, and sees a line chart of their average severity over the last 30 days. Built for the AidenAI build round.

## Features

- **Data model:** `symptom_logs` table with patient ID, description, severity (1-10) and timestamp.
- **`POST /symptoms`:** creates an entry. Rejects empty/whitespace-only descriptions and severity outside 1-10 with a `422` and a clear message.
- **`GET /symptoms/{patient_id}`:** all logs for one patient, sorted oldest to newest by timestamp.
- **`GET /symptoms/{patient_id}/trend`:** average severity per day for the last 30 days (`?days=` can change the window, 1-365). Powers the chart.
- **React front end:** form, history table (latest entry at the bottom), colour-coded severity badges, 30-day line chart.
- **Front-end error handling:** friendly messages for network failures, timeouts, validation errors and server errors, plus a "Try again" button.

## Tech stack

- Backend: Python, FastAPI, SQLAlchemy, SQLite
- Frontend: React (Vite), Recharts
- Tests: pytest (backend)

## Project structure

```
healthtrack/
  backend/
    app/
      database.py   # engine, session factory, get_db dependency
      models.py     # SymptomLog table
      schemas.py    # request/response validation (Pydantic)
      routes.py     # the three endpoints
      main.py       # app setup, CORS
    tests/          # pytest suite
    seed_demo.py    # optional demo data
    requirements.txt
  frontend/
    src/
      api.js        # the only file that talks to the backend
      dates.js      # timestamp formatting helpers
      components/   # SymptomForm, SymptomTable, SeverityChart
      App.jsx
```

## Setup and run

You need Python 3.11+ and Node.js 20.19+. Use two terminals.

**Backend** (terminal 1):

```bash
cd backend
python -m venv venv
# Windows PowerShell:  .\venv\Scripts\Activate.ps1
# macOS/Linux:         source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API runs at http://127.0.0.1:8000 and interactive docs are at http://127.0.0.1:8000/docs. The SQLite file `healthtrack.db` is created automatically on first start.

**Frontend** (terminal 2):

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

**Optional demo data** (fills 14 days of sample logs for patients 1 and 2; this deletes existing logs):

```bash
cd backend
python seed_demo.py
```

**Run the tests:**

```bash
cd backend
pytest -v
```

## Key decisions

- **Validation in two layers.** Pydantic rules reject bad input at the API (`min_length`, `ge=1`, `le=10`, whitespace stripped). A database `CHECK` constraint on severity is the safety net. The form also checks for empty input so users get instant feedback, but the server never trusts the client.
- **The server sets the timestamp.** The client cannot send one, so logs can't be back-dated or faked.
- **Stable sorting.** Logs are ordered by timestamp, with `id` as a tie-breaker, so order is deterministic.
- **Empty results are `200 []`, not 404.** A patient with no logs yet is a valid state.
- **Aggregation in the database.** The trend endpoint groups and averages in SQL, so the front end only draws. Days with no logs are left out rather than invented.
- **CORS limited** to the front end's origin and to the GET/POST methods used, instead of allowing every site.
- **Small API layer on the front end.** `api.js` holds the base URL (overridable with `VITE_API_URL`), a request timeout, and the mapping from failures to friendly messages, so components stay simple.
- **Tests use an in-memory database** swapped in through FastAPI's dependency override, so tests never touch real data. Sorting tests insert rows out of order so they fail if the sort is removed.
- **SQLite** because it needs no setup and fits a small exercise.

## Known limitations

- No authentication (not required by the brief). Patient ID is chosen in the UI, so any user can view any patient's logs. A real app would tie logs to a signed-in user.
- Trend days are split at midnight **UTC**, not in the patient's local timezone.
- SQLite drops the timezone marker, so the front end treats API timestamps as UTC.
- There are no front-end automated tests; the backend is the tested part.

## AI usage

**Tool used:** Claude (Anthropic), through the claude.ai chat.

**What it helped with:**
- Planning the build order and choosing the stack (FastAPI, SQLite, React with Vite, Recharts).
- Drafting the backend code (model, schemas, endpoints), the pytest suite, the React components, the seed script and this README.
- Explaining errors and concepts (virtual environments, CORS, React hooks) as I went.

**What I verified or changed afterwards:**
- I ran every step myself and committed after each one.
- I tested the endpoints by hand in the FastAPI docs page, including invalid inputs.
- I ran the backend test suite and it passes.
- I tested failures on purpose by stopping the backend, then checked the form message, the table message and the "Try again" recovery.
- I checked the layout in the browser's phone view.
- I fixed setup problems I hit along the way, such as a file created in the wrong folder, and I kept the code I could explain.

## Author

Hansitha Reddy