# RetailMind AI

RetailMind AI is a retail business intelligence platform built with Django,
MongoDB, Machine Learning, and LangGraph. It combines operational dashboards,
REST APIs, forecasting and clustering, churn analysis, and a controlled
multi-agent workflow.

## Overview

Retail teams need a consolidated way to monitor revenue, inventory, customers,
orders, predictions, and strategic recommendations. RetailMind AI provides a
modular foundation for those workflows while clearly separating real records,
demonstration datasets, mock agent responses, and externally configured services.

## Objectives

- Present retail KPIs and operational activity.
- Integrate MongoDB-backed business documents and REST APIs.
- Provide sales, segmentation, and churn ML workflows.
- Coordinate Analytics, Prediction, Research, Strategy, and Manager agents.
- Preserve authentication and conversation ownership.
- Prepare local and hosted production configuration.

## Key features

- Responsive SaaS dashboard and navigation.
- Session-based registration, login, and logout.
- Customer, product, order, sale, prediction, report, and conversation APIs.
- Sales forecast, K-Means segmentation, and churn risk outputs.
- LangGraph workflow and MongoDB conversation memory.
- Optional OpenAI and Tavily integrations with mock/fallback modes.
- WhiteNoise static-file support and health endpoint.

## Technology stack

- Python 3.14, Django 6, Django REST Framework
- django-mongodb-backend, MongoDB/PyMongo
- HTML5, CSS3, JavaScript, Chart.js
- pandas, NumPy, scikit-learn, XGBoost, joblib, Matplotlib
- LangChain, LangGraph, langchain-openai

## Architecture

```text
Frontend -> Django views/templates -> REST APIs
Django -> MongoDB document models
Phase 4 ML -> saved artifacts -> Django ML APIs
Agent workflow -> LangGraph -> controlled MongoDB/ML/research tools
```

## Folder structure

```text
backend/
  config/
  dashboard/
  analytics/
  predictions/
  agents/
  database/
frontend/
  templates/
  static/
machine_learning/
agentic_ai/
docs/
tests/
notebooks/
```

## Machine Learning

- Sales: Linear Regression and Random Forest comparison; MAE, RMSE, R2.
- Segmentation: StandardScaler and K-Means; cluster summaries.
- Churn: Logistic Regression and Random Forest; accuracy, precision, recall,
  F1, and ROC-AUC.

Synthetic fallback data is clearly labelled and must not be treated as real
business results.

## Database design

MongoDB collections/documents cover customers, products, orders, sales,
predictions, agent conversations, business reports, and Django auth data.
Cross-document references use ObjectIds or embedded JSON rather than assuming
relational ForeignKey behavior.

## Local installation

```powershell
py -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
copy .env.example .env
cd backend
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

## Environment configuration

Set secrets in `.env`, never in source control:

```text
DJANGO_SECRET_KEY=<required long random secret>
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost
DJANGO_ENV=development
MONGODB_URI=<MongoDB or Atlas URI>
MONGODB_NAME=<database>
OPENAI_API_KEY=<optional>
OPENAI_MODEL=gpt-4o-mini
TAVILY_API_KEY=<optional>
CSRF_TRUSTED_ORIGINS=
```

Atlas network access and database-user permissions must be configured manually.

## API overview

- `/api/customers/`, `/api/products/`, `/api/orders/`, `/api/sales/`
- `/api/predictions/`, `/api/conversations/`, `/api/reports/`
- `/api/ml/sales-forecast/`
- `/api/ml/customer-segments/`
- `/api/ml/churn-predictions/`
- `/api/ml/model-performance/`
- `POST /api/agents/chat/`
- `GET /api/agents/conversations/`
- `GET /api/agents/conversations/{id}/`
- `GET /api/agents/status/`
- `POST /api/agents/workflow/`
- `/api/dashboard-summary/`
- `/health/`

## Testing

```powershell
cd backend
..\.venv\Scripts\python.exe manage.py check
..\.venv\Scripts\python.exe manage.py test
..\.venv\Scripts\python.exe manage.py collectstatic --noinput
```

## Deployment

Render configuration is included in `render.yaml`. Suitable hosting platforms
must support Django/Python, MongoDB network access, environment variables,
static assets, and a persistent web process. The application may be prepared
for deployment but is not publicly deployed unless explicitly configured.

Representative build/start commands:

```text
Build: pip install -r requirements.txt && python backend/manage.py collectstatic --noinput
Start: cd backend && gunicorn config.wsgi:application --bind 0.0.0.0:$PORT
Health: /health/
```

Set production `DJANGO_ENV=production`, production secret/hosts, Atlas URI/name,
HTTPS-origin CSRF settings, and secure cookie settings on the host.

## Screenshots

<!-- Add dashboard screenshots here. -->

## Known limitations

- Live OpenAI and Tavily integrations require valid credentials.
- Some ML/analytics views use demonstration or empty-data fallbacks.
- Browser visual/manual QA was not performed through a shared browser session.
- Production deployment and public URL publication require explicit host setup.
