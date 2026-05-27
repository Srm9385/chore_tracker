# Chore Tracker

Personal chore and task management application built with Python and Flask. Track recurring and one-time chores, log completions, and visualize trends over time. Includes an AI brain dump feature that parses plain-English chore descriptions into structured entries.

## Features

- Define chores with recurrence schedules (weekly, monthly, etc.) or as one-time tasks
- Assign chores to Areas (yard, garage, car) and/or Rooms (kitchen, bathroom, bedroom)
- Log completions with optional notes
- Dashboard: overdue count, completions over time, completions by type/area/room (Chart.js)
- AI Brain Dump: type chores in plain English → LLM parses → review and approve suggestions
- Admin panel: full CRUD for Areas, Rooms, Chore Types, and Chores
- All JS/CSS bundled locally — works fully offline

## Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python 3.10+, Flask 3.0, SQLAlchemy 2.0 |
| Database | PostgreSQL 12+ |
| Migrations | Flask-Migrate (Alembic) |
| Forms/CSRF | Flask-WTF |
| Auth | Flask-Login |
| AI | OpenAI-compatible API (local Ollama or cloud) |
| Frontend | Pico CSS, Chart.js, Tabulator.js, Luxon.js |

## Setup and Installation

### 1. Install PostgreSQL (Arch / CachyOS)

```bash
# Install
sudo pacman -S postgresql

# Initialize data directory (first time only)
sudo -u postgres initdb -D /var/lib/postgres/data

# Enable and start service
sudo systemctl enable --now postgresql

# Verify running
sudo systemctl status postgresql
```

### 2. Create Database and User

```bash
sudo -u postgres psql
```

Inside the `psql` shell:

```sql
CREATE USER chore_user WITH PASSWORD 'your_password_here';
CREATE DATABASE chore_db OWNER chore_user;
\l    -- verify database appears
\q
```

### 3. Application Setup

```bash
cd /path/to/chore-tracker

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

### 4. Environment Configuration

```bash
cp .env.example .env
```

Edit `.env`:

```dotenv
DATABASE_URL=postgresql://chore_user:your_password_here@localhost:5432/chore_db
SECRET_KEY=some-long-random-string

# Optional — AI brain dump feature
OPENAI_API_BASE=http://localhost:11434/v1
OPENAI_API_KEY=ollama
OPENAI_MODEL_NAME=llama3.1:8b
```

### 5. Database Initialization

```bash
flask db init
flask db migrate -m "Initial schema"
flask db upgrade
flask seed
```

### 6. Run

```bash
flask run
```

Open `http://127.0.0.1:5000` — login: **admin / admin**

---

## AI Brain Dump (Optional)

Requires a running Ollama instance (local or remote).

### Install and Start Ollama (Arch / CachyOS)

```bash
# Install
sudo pacman -S ollama

# Start service
sudo systemctl enable --now ollama

# Pull a model
ollama pull llama3.1:8b

# Verify model available
ollama list
```

Then set in `.env`:

```dotenv
OPENAI_API_BASE=http://localhost:11434/v1
OPENAI_API_KEY=ollama
OPENAI_MODEL_NAME=llama3.1:8b
```

If Ollama runs on another machine, replace `localhost` with that machine's IP.

---

## Troubleshooting

### PostgreSQL

**Connection refused / pg not running:**
```bash
sudo systemctl status postgresql
sudo systemctl start postgresql
```

**`peer authentication failed`:**

Edit `/var/lib/postgres/data/pg_hba.conf` — change the `local` line:
```
# Before
local   all   all   peer
# After
local   all   all   scram-sha-256
```
Then restart: `sudo systemctl restart postgresql`

**`initdb: directory exists but is not empty`:**
Data directory already initialized — skip `initdb`, just start the service.

**Drop and recreate DB (clean slate):**
```bash
sudo -u postgres psql
```
```sql
DROP DATABASE chore_db;
CREATE DATABASE chore_db OWNER chore_user;
\q
```
Then re-run: `flask db upgrade && flask seed`

---

### Ollama / AI Brain Dump

**"AI connection failed" error in brain dump:**

1. Check Ollama service is running:
   ```bash
   sudo systemctl status ollama
   sudo systemctl start ollama
   ```

2. Verify endpoint responds:
   ```bash
   curl http://localhost:11434/api/tags
   # or if remote:
   curl http://<ip>:11434/api/tags
   ```

3. Verify model is pulled:
   ```bash
   ollama list
   # if missing:
   ollama pull llama3.1:8b
   ```

4. Check `.env` vars match exactly:
   ```dotenv
   OPENAI_API_BASE=http://<host>:11434/v1   # note: /v1 suffix required
   OPENAI_API_KEY=ollama
   OPENAI_MODEL_NAME=llama3.1:8b            # must match ollama list output
   ```

5. Restart Flask after changing `.env`.

**Brain dump returns no chores:**
Rephrase the input — be explicit about frequency. Example:
> `mow lawn every week, clean bathroom monthly, change furnace filter every 3 months`
