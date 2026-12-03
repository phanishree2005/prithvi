import os
from pathlib import Path

BASE_DIR = Path(__file__).parent

files_to_create = {
    # 1. Dockerfiles
    "apps/backend/Dockerfile": """# Build stage
FROM python:3.11-slim as builder
WORKDIR /app
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /app/wheels -r requirements.txt

# Final stage
FROM python:3.11-slim
WORKDIR /app
COPY --from=builder /app/wheels /wheels
COPY --from=builder /app/requirements.txt .
RUN pip install --no-cache /wheels/*
COPY . /app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
""",
    "apps/frontend/Dockerfile": """# Build stage
FROM node:18-alpine AS builder
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
RUN npm run build

# Production stage
FROM node:18-alpine
WORKDIR /app
COPY --from=builder /app/next.config.js ./
COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static
EXPOSE 3000
CMD ["node", "server.js"]
""",

    # 2. Kubernetes
    "kubernetes/backend-deployment.yaml": """apiVersion: apps/v1
kind: Deployment
metadata:
  name: prithvi-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: prithvi-backend
  template:
    metadata:
      labels:
        app: prithvi-backend
    spec:
      containers:
      - name: backend
        image: prithvi/backend:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: backend-config
---
apiVersion: v1
kind: Service
metadata:
  name: backend-service
spec:
  selector:
    app: prithvi-backend
  ports:
  - port: 80
    targetPort: 8000
""",
    "kubernetes/frontend-deployment.yaml": """apiVersion: apps/v1
kind: Deployment
metadata:
  name: prithvi-frontend
spec:
  replicas: 2
  selector:
    matchLabels:
      app: prithvi-frontend
  template:
    metadata:
      labels:
        app: prithvi-frontend
    spec:
      containers:
      - name: frontend
        image: prithvi/frontend:latest
        ports:
        - containerPort: 3000
---
apiVersion: v1
kind: Service
metadata:
  name: frontend-service
spec:
  selector:
    app: prithvi-frontend
  ports:
  - port: 80
    targetPort: 3000
""",
    "kubernetes/ingress.yaml": """apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: prithvi-ingress
  annotations:
    nginx.ingress.kubernetes.io/rewrite-target: /
spec:
  rules:
  - host: prithvi.gov.in
    http:
      paths:
      - path: /api
        pathType: Prefix
        backend:
          service:
            name: backend-service
            port:
              number: 80
      - path: /
        pathType: Prefix
        backend:
          service:
            name: frontend-service
            port:
              number: 80
""",

    # 3. GitHub Actions
    ".github/workflows/ci.yml": """name: PRITHVI CI Pipeline

on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

jobs:
  test-backend:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install pytest httpx
        pip install -r apps/backend/requirements.txt
    - name: Run PyTest
      run: |
        pytest apps/backend/tests/

  build-frontend:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Use Node.js
      uses: actions/setup-node@v3
      with:
        node-version: '18.x'
    - name: Build Next.js App
      run: |
        cd apps/frontend
        npm ci
        npm run build
""",

    # 4. Automated Testing
    "apps/backend/tests/__init__.py": "",
    "apps/backend/tests/conftest.py": """import pytest
from fastapi.testclient import TestClient
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3]))

from apps.backend.main import app

@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
""",
    "apps/backend/tests/test_api.py": """def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_root(client):
    response = client.get("/")
    assert response.status_code == 200
"""
}

def main():
    print("Executing Phase 5 Scaffold (DevOps & Testing)...")
    for filepath, content in files_to_create.items():
        full_path = BASE_DIR / filepath
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created: {filepath}")
    print("Phase 5 Scaffold Complete!")

if __name__ == "__main__":
    main()
