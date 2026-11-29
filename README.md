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

### Create the first admin account on Render Free

Render's free web service does not provide Shell access. To create an initial admin
account, add these environment variables to the web service in the Render dashboard:

- `CREATE_RENDER_ADMIN=true`
- `RENDER_ADMIN_USERNAME`
- `RENDER_ADMIN_EMAIL`
- `RENDER_ADMIN_PASSWORD` (mark this value secret)

Saving the variables triggers a deploy. After it completes, remove all four variables
and save again to trigger another deploy. The startup command creates the account only
when the flag is exactly `true`; it does not change an existing superuser's password.
Then sign in at `/admin/`. Do not reuse a password from another service.

If you need to replace the password for an existing Render admin, set
`RESET_RENDER_ADMIN_PASSWORD=true` and update `RENDER_ADMIN_PASSWORD` to a new secret.
After the deploy completes, remove that flag and the other temporary admin variables.

This free configuration is for demos only: Render's free database expires after
its free-service lifetime, and uploaded files in `media/` are not persistent across
web-service restarts or deploys. Do not store important research data there. Use
paid persistent storage and a paid database for a durable deployment.
