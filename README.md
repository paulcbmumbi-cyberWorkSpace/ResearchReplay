# ResearchReplay

ResearchReplay is a modular Django platform for reproducible research pipelines.

## Phase 1

Phase 1 provides the Django project scaffold, PostgreSQL-ready settings, Redis/Celery
integration, REST Framework configuration, Docker Compose services, and six application
modules:

- `apps.experiments`
- `apps.execution`
- `apps.diagnostics`
- `apps.repairs`
- `apps.versioning`
- `apps.reporting`

Execution, repair, DVC, and Docker integration begin in later phases.

## Local setup

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements/development.txt
cp .env.example .env
python manage.py migrate
python manage.py runserver
```

SQLite is the default for local development. Set `USE_SQLITE=false` and PostgreSQL
environment variables to use PostgreSQL.

## Tests

```bash
pytest
python manage.py check
```

## Docker Compose

Copy `.env.example` to `.env`, configure credentials, then run:

```bash
docker compose up --build
```

## Render demo deployment

The `render.yaml` Blueprint creates a free web service and PostgreSQL database.
Push the project to GitHub, then select **New + → Blueprint** in Render and connect
the `ResearchReplay` repository. Render will build and deploy the `main` branch.

This free configuration is for demos only: Render's free database expires after
its free-service lifetime, and uploaded files in `media/` are not persistent across
web-service restarts or deploys. Do not store important research data there. Use
paid persistent storage and a paid database for a durable deployment.
