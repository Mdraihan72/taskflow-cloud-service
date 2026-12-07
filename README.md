# TaskFlow — a cloud-ready priority task service

A small full-stack service that stores tasks, orders them by priority, and
serves both a JSON REST API and a lightweight web UI. Built to practise the
fundamentals a software engineer uses every day: clean object-oriented design,
core data structures, automated tests, logging, containerisation, and
cloud deployment.

**Stack:** Python 3 (standard library only) &middot; vanilla JavaScript / HTML / CSS &middot; Docker

---

## What it demonstrates

| Area | Where to look |
|------|---------------|
| Object-oriented design | `app/models.py` — `Task`, `Priority`, `Status` with encapsulated state transitions |
| Data structures & algorithms | `app/scheduler.py` — binary **min-heap** (O(log n)); `app/cache.py` — **LRU cache** (hash map + doubly linked list, O(1)) |
| Service / API design | `app/service.py`, `app/server.py` — REST endpoints over `http.server`, threaded for concurrency |
| Testing | `tests/` — 20+ unit tests with `unittest` |
| Reliability & diagnosability | health endpoint, cache hit/miss stats, structured logging |
| Deployment | `Dockerfile` + AWS / GCP notes below |

---

## Run locally

No dependencies to install.

```bash
python -m app.server
# then open http://localhost:8080
```

Or with Docker:

```bash
docker build -t taskflow .
docker run -p 8080:8080 taskflow
```

## Run the tests

```bash
python -m unittest discover -s tests -v
```

---

## API

| Method | Path | Description |
|--------|------|-------------|
| GET  | `/api/health` | Service status and active task count |
| GET  | `/api/tasks` | List all tasks (ordered by priority) |
| GET  | `/api/tasks/next` | Peek the most urgent active task |
| POST | `/api/tasks` | Create a task `{ "title", "priority", "description" }` |
| POST | `/api/tasks/complete` | Mark a task done `{ "id" }` |
| GET  | `/api/stats` | Active count + cache hit/miss ratio |

Example:

```bash
curl -X POST http://localhost:8080/api/tasks \
  -H "Content-Type: application/json" \
  -d '{"title":"Ship the feature","priority":"high"}'
```

---

## Deploy to the cloud

The image listens on `$PORT` (default 8080), so it drops straight into most
container platforms.

### Google Cloud Run

```bash
gcloud run deploy taskflow \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated
```

### AWS App Runner (from a container image)

```bash
# Build and push to Amazon ECR, then:
aws apprunner create-service \
  --service-name taskflow \
  --source-configuration '{"ImageRepository":{"ImageIdentifier":"<account>.dkr.ecr.<region>.amazonaws.com/taskflow:latest","ImageConfiguration":{"Port":"8080"},"ImageRepositoryType":"ECR"}}'
```

---

## Project layout

```
taskflow-cloud-service/
├── app/
│   ├── models.py      # domain objects (OOP)
│   ├── cache.py       # LRU cache (DSA)
│   ├── scheduler.py   # priority min-heap (DSA)
│   ├── service.py     # application layer
│   └── server.py      # HTTP API + static frontend
├── frontend/          # vanilla JS UI
├── tests/             # unittest suite
├── Dockerfile
└── README.md
```

## Possible next steps

- Persist tasks to PostgreSQL instead of in-memory state
- Add authentication and per-user task lists
- Wire up a CI pipeline (GitHub Actions) to run the tests on every push
