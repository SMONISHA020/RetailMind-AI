RetailMind AI

Industry-level AI-powered retail business intelligence platform. Phase 1 establishes
the Django/MongoDB foundation; later phases will add the frontend, machine learning,
and agentic AI modules.

PHASE 1 SETUP

Prerequisites

- Windows PowerShell
- Python 3.14
- Git
- MongoDB reachable locally or MongoDB Atlas credentials

Create and activate the environment

From the project root:

py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

If PowerShell blocks activation:

Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\\.venv\\Scripts\\Activate.ps1

Configure environment variables

Copy .env.example to .env, then set:

- DJANGO_SECRET_KEY to a long random value
- DJANGO_ALLOWED_HOSTS to the hostnames Django should serve
- MONGODB_URI to a local MongoDB URI or Atlas URI
- MONGODB_DATABASE to the target database name
- OPENAI_API_KEY only when Agentic AI is configured in later phases

The Atlas URI format is:

mongodb+srv://<username>:<password>@<cluster-host>/<database>?retryWrites=true&w=majority

Do not commit .env. The repository ignore rules exclude it.

Run and verify

cd backend
..\\.venv\\Scripts\\python.exe manage.py check
..\\.venv\\Scripts\\python.exe manage.py migrate
..\\.venv\\Scripts\\python.exe manage.py runserver 127.0.0.1:8000

Open http://127.0.0.1:8000/. A Django success page confirms that the foundation
server is running.

IMPORTANT PHASE 1 FILES

- backend/manage.py: Django command entry point.
- backend/config/settings.py: project settings, environment loading, MongoDB, and installed apps.
- backend/config/: project-level URL, WSGI, ASGI, and application configuration.
- backend/dashboard, backend/analytics, backend/predictions, backend/agents,
  and backend/database: modular Django application scaffolds.
- requirements.txt: Phase 1 Python dependencies.
- .env.example: secret and database variable template; never add real credentials.
- .gitignore: prevents local environments and secrets from being committed.
