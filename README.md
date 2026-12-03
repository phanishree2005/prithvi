# PRITHVI Digital Twin Platform

**AI-Powered Climate Intelligence, Geospatial Simulation & Disaster Resilience Digital Twin**

[![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.103-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Next.js](https://img.shields.io/badge/Next.js-16.2-000000?logo=next.js&logoColor=white)](https://nextjs.org/)
[![React](https://img.shields.io/badge/React-19.2-61DAFB?logo=react&logoColor=black)](https://react.dev/)
[![PostGIS](https://img.shields.io/badge/PostGIS-15--3.3-336791?logo=postgresql&logoColor=white)](https://postgis.net/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-Ready-326CE5?logo=kubernetes&logoColor=white)](https://kubernetes.io/)
[![Terraform](https://img.shields.io/badge/Terraform-AWS-7B42BC?logo=terraform&logoColor=white)](https://www.terraform.io/)

---

## Executive Summary

**PRITHVI** is an end-to-end, full-stack **Climate Intelligence Digital Twin** designed for climate researchers, urban planners, and disaster management teams. Moving beyond static dashboards or generic LLM wrappers, PRITHVI fuses **geospatial analytics (PostGIS + Leaflet)**, **predictive ML forecasting (XGBoost)**, **real-time IoT anomaly streaming (Redis Pub/Sub + WebSockets)**, and an **enterprise-grade Generative AI Copilot (`gemini-2.5-flash`)** into a unified decision-support platform.

Built with production-oriented microservices patterns, the repository includes **REST + GraphQL APIs**, an **official Python SDK (`prithvi-sdk`)**, **Prometheus/Grafana observability**, **MLflow experiment tracking**, **Locust load-testing**, **Docker/Kubernetes manifests**, and **Terraform IaC** for cloud deployment.

---

## System Architecture

```mermaid
flowchart TB
    subgraph Client["Frontend & External Clients"]
        UI["Next.js 16 + React 19 Dashboard<br/>Leaflet Map · Recharts · Tailwind Typography"]
        SDK["prithvi-sdk (Python SDK)"]
        QGIS["QGIS Plugin"]
        CLI["PRITHVI Developer CLI"]
    end

    subgraph Gateway["Backend API & Streaming (FastAPI)"]
        REST["REST API (/api/v1/*)<br/>Auth · Forecasts · Simulation · Geospatial · Copilot"]
        GQL["Strawberry GraphQL (/api/v1/graphql)"]
        WS["WebSocket Stream (/ws/iot-alerts)"]
        PROM["Prometheus Telemetry (/metrics)"]
    end

    subgraph Intelligence["AI, ML & Geospatial Engines"]
        XGB["XGBoost Forecast Engine<br/>(packages/ai/inference.py)"]
        LLM["Live LLM Copilot (Gemini 2.5 Flash)<br/>& ReAct Agent (packages/copilot/)"]
        GEO["Geospatial Risk Buffer Engine<br/>(packages/geospatial/analyzer.py)"]
    end

    subgraph DataInfra["Data, Messaging & MLOps"]
        PG["PostgreSQL 15 + PostGIS 3.3"]
        REDIS["Redis 7 (Pub/Sub & Celery Broker)"]
        MINIO["MinIO (S3-Compatible Object Storage)"]
        MLF["MLflow Tracking & Model Registry"]
    end

    UI -->|HTTPS / REST| REST
    UI -->|WebSocket| WS
    SDK --> REST
    CLI --> REST
    QGIS --> PG

    REST --> XGB
    REST --> LLM
    REST --> GEO
    GQL --> PG
    WS <--> REDIS

    XGB --> MLF
    REST --> PG
    REST --> MINIO
```

---

## Key Capabilities

### 1. Global Interactive Geospatial Digital Twin
* **Dynamic Global Geocoding**: Integrates the **OpenStreetMap Nominatim API** to search and fly to any village, district, city, or country worldwide with smooth `react-leaflet` camera transitions and graceful error handling.
* **Flood-Risk Buffer Modeling**: Computes dynamic geospatial flood-risk polygons based on coordinates and precipitation intensity via `/api/v1/geospatial/risk-buffer`.
* **QGIS Integration**: Includes `plugins/qgis-plugin/` to connect QGIS directly to the PostGIS spatial database for overlaying AI forecasts onto topological maps.

### 2. Predictive Forecasting & "What-If" Scenario Simulation
* **XGBoost Inference Engine** (`packages/ai/inference.py`): Generates multi-day temperature and rainfall predictions using temporal (`day_of_year`), spatial (`region_id`), and lagged meteorological features (`prev_temp_c`, `prev_rainfall_mm`).
* **Interactive Delta Simulation** (`/api/v1/simulation/`): Allows decision-makers to perturb temperature (`temp_delta_c`) and rainfall (`rainfall_delta_pct`) parameters in real time and visualize projected impacts with **Recharts**.

### 3. Enterprise Generative AI Climate Copilot
* **Live LLM Engine (`gemini-2.5-flash`)**: Implemented in `packages/copilot/rag.py` with strict executive prompt engineering tailored for disaster management:
  * **Status Badges**: `🟢 Forecast Ready`, `🟡 Historical Analysis`, `🔵 Simulation`, `🔴 Forecast Unavailable`
  * **Structured Markdown Tables**: Rendered cleanly in the UI via `react-markdown`, `remark-gfm`, and `@tailwindcss/typography`
  * **Actionable Briefs**: Concise reasoning, confidence indicators, historical statistical context, disaster-response recommendations, and suggested UI actions
* **Agentic ReAct Workflow** (`packages/copilot/agent.py`): Prototype Reasoning + Acting agent with tool-calling hooks (`query_climate_db`, `run_simulation`).

### 4. Real-Time IoT Anomaly Streaming
* **Async WebSocket Pipeline** (`/ws/iot-alerts`): Subscribes to the Redis Pub/Sub channel (`prithvi_iot_alerts`) to stream live regional climate anomalies (e.g., *Flash Flood Risk*, *Heatwave Detected*, *Soil Moisture Drop*, *Groundwater Depletion*) with severity levels (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) and automatic demo-stream fallback when Redis is offline.
* **Avro Event Contracts**: Standardized event schema defined in `events/schemas/weather_anomaly.avsc`.

### 5. Dual API Surface, SDK & Extensibility
* **REST + GraphQL**: Full FastAPI REST router (`/api/v1`) alongside a **Strawberry GraphQL** endpoint (`/api/v1/graphql`).
* **Official Python SDK** (`sdk/python/`): Installable `prithvi-sdk` package exposing `PrithviClient` (`get_forecast`, `run_simulation`).
* **Developer CLI** (`cli/main.py`): Command-line utility for checking system status and running test suites.

### 6. Production MLOps, Observability & Governance
* **Telemetry & Alerting**: Custom `PrometheusMiddleware` exposing `/metrics`, paired with Grafana dashboard definitions (`observability/dashboards/grafana-dashboard.json`) and Prometheus latency alert rules (`observability/alerts/prometheus-rules.yml`).
* **Experiment Tracking**: MLflow integration (`packages/ai/mlflow_tracker.py`) logging hyperparameters and epoch-level RMSE metrics.
* **Load Testing**: Locust performance test suite (`devops/scripts/locustfile.py`).
* **AI Ethics & Data Privacy**: Governance documentation (`docs/governance/ai_ethics.md`, `docs/governance/data_privacy.md`) covering SHAP explainability, geographic bias mitigation, Human-in-the-Loop (HITL) verification, and DPDP/SOC2-aligned telemetry anonymization.

---

## Benchmarks & Evaluation Metrics

The repository tracks model and retrieval evaluation benchmarks in `evaluation/benchmarks/accuracy_report.md` and `rag/evaluation/retrieval_metrics.json`:

### Climate Forecasting Model Comparison
| Model | RMSE (Temperature) | MAE (Rainfall) | Inference Latency |
| :--- | :---: | :---: | :---: |
| **XGBoost (Baseline)** | `1.8` | `4.5` | `12ms` |
| **LSTM (PyTorch)** | `1.4` | `3.2` | `45ms` |
| **Temporal Fusion Transformer** | `1.1` | `2.8` | `150ms` |

### RAG Retrieval Evaluation (`test_set_size: 1500`, `FAISS (Local)`)
| Metric | Score |
| :--- | :---: |
| **Mean Reciprocal Rank (MRR)** | `0.85` |
| **Hit Rate @ K=5** | `0.92` |
| **NDCG @ 10** | `0.88` |

---

## Repository Structure

```text
PRITHVI/
├── apps/
│   ├── backend/                 # FastAPI application, REST/GraphQL/WS endpoints, tests, Dockerfile
│   └── frontend/                # Next.js 16 + React 19 + Tailwind v4 + Leaflet + Recharts UI
├── packages/
│   ├── ai/                      # XGBoost inference engine & MLflow experiment tracker
│   ├── copilot/                 # Gemini 2.5 Flash LLM Copilot & ReAct agent tools
│   └── geospatial/              # Flood-risk buffer & spatial analysis engine
├── services/                    # Data platform ETL & background service modules
├── database/                    # SQLAlchemy / GeoAlchemy2 PostGIS models & schemas
├── sdk/python/                  # Installable Python SDK (prithvi-sdk)
├── plugins/qgis-plugin/         # QGIS PostGIS integration plugin
├── cli/                         # PRITHVI developer CLI
├── devops/
│   ├── docker/                  # Docker Compose (PostGIS, Redis, MinIO)
│   ├── terraform/               # AWS RDS + ECS infrastructure-as-code
│   └── scripts/                 # Locust load testing suite
├── kubernetes/                  # K8s deployments & services (backend & frontend)
├── observability/               # Grafana dashboards & Prometheus alert rules
├── evaluation/ & benchmarks/    # Model accuracy & latency benchmark reports
├── rag/ & prompts/              # Retrieval evaluation metrics & Copilot system prompts
├── events/ & contracts/         # Avro schemas & service contracts
├── docs/                        # PRD, C4 architecture diagrams, AI ethics & privacy governance
├── Makefile                     # Developer workflow automation (up, down, test, seed, lint)
├── render.yaml                  # Render backend + PostgreSQL deployment spec
└── vercel.json                  # Vercel frontend deployment spec
```

---

## API Reference

| Protocol | Endpoint | Method | Description |
| :--- | :--- | :---: | :--- |
| **REST** | `/health` | `GET` | Service health check |
| **REST** | `/metrics` | `GET` | Prometheus telemetry metrics |
| **REST** | `/api/v1/auth/login` | `POST` | OAuth2 JWT bearer token authentication |
| **REST** | `/api/v1/geospatial/regions` | `GET` | List monitored regions with coordinates |
| **REST** | `/api/v1/geospatial/risk-buffer` | `POST` | Compute flood-risk polygon buffer for lat/lon & rainfall |
| **REST** | `/api/v1/forecasts/` | `POST` | Generate multi-day XGBoost temperature & rainfall forecasts |
| **REST** | `/api/v1/simulation/` | `POST` | Run "what-if" climate delta simulations |
| **REST** | `/api/v1/copilot/chat` | `POST` | Query the Gemini 2.5 Flash Climate Intelligence Copilot |
| **GraphQL** | `/api/v1/graphql` | `POST` | Query structured climate data via Strawberry GraphQL |
| **WebSocket** | `/ws/iot-alerts` | `WS` | Real-time IoT climate anomaly stream (Redis Pub/Sub) |

---

## Quickstart & Local Development

### Prerequisites
* **Python 3.11+**
* **Node.js 18+** & `npm`
* **Docker & Docker Compose** (optional, for PostGIS, Redis, and MinIO)
* **Google Gemini API Key** (for the AI Copilot)

### 1. Start Core Infrastructure (PostGIS, Redis, MinIO)
```bash
make up
# Equivalent to: cd devops/docker && docker-compose up -d
```

### 2. Configure & Run the Backend (FastAPI)
```bash
# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate        # Linux / macOS
# .venv\Scripts\activate         # Windows PowerShell

# Install dependencies
pip install -r apps/backend/requirements.txt
pip install google-generativeai python-dotenv joblib pandas scikit-learn xgboost prometheus-client strawberry-graphql

# Configure environment variables
# Create apps/backend/.env with:
# GEMINI_API_KEY=your_gemini_api_key_here

# Launch API server (http://localhost:8000)
uvicorn apps.backend.main:app --reload --host 0.0.0.0 --port 8000
```
Interactive Swagger documentation is available at `http://localhost:8000/docs`.

### 3. Run the Frontend (Next.js)
```bash
cd apps/frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your browser.

### 4. Run Tests & Linting
```bash
make test    # Runs pytest apps/backend/tests/
make lint    # Runs flake8 apps/ packages/ services/
```

---

## Deployment

* **Backend (Render)**: Configured via `render.yaml` (`uvicorn apps.backend.main:app --host 0.0.0.0 --port $PORT`) with managed PostgreSQL.
* **Frontend (Vercel)**: Configured via `vercel.json` pointing to `apps/frontend/.next` and `NEXT_PUBLIC_API_URL`.
* **Containers & Orchestration**: Multi-stage Dockerfiles in `apps/backend/Dockerfile` and `apps/frontend/Dockerfile`, with Kubernetes manifests in `kubernetes/`.
* **Cloud Infrastructure (AWS)**: Terraform configuration in `devops/terraform/main.tf` provisioning RDS PostgreSQL and an ECS cluster in `ap-south-1`.

---

## Author

**Phanishree N**  
GitHub: [@phanishree2005](https://github.com/phanishree2005)
