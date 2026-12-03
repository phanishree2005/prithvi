import os
from pathlib import Path

BASE_DIR = Path(__file__).parent

files_to_create = {
    # 1. Advanced Agentic AI
    "packages/copilot/tools.py": """def query_climate_db(region: str) -> str:
    \"\"\"Mock tool to query the PostgreSQL database for climate data.\"\"\"
    return f"Retrieved historical temperature for {region}: 32°C average."

def run_simulation(region: str, temp_delta: float) -> str:
    \"\"\"Mock tool to run XGBoost simulation.\"\"\"
    return f"Simulated {region} with {temp_delta}°C increase. Projected Risk: HIGH."

AVAILABLE_TOOLS = {
    "query_climate_db": query_climate_db,
    "run_simulation": run_simulation
}
""",
    "packages/copilot/agent.py": """import re
from .tools import AVAILABLE_TOOLS

class ReActAgent:
    def __init__(self):
        self.memory = []

    def run(self, prompt: str) -> str:
        # A mock implementation of a ReAct (Reasoning + Acting) loop
        self.memory.append({"role": "user", "content": prompt})
        
        # Simulate LLM thinking
        thought = f"I need to extract the region from '{prompt}' and use tools."
        
        # Regex to simulate intent extraction
        if "simulate" in prompt.lower() and "mumbai" in prompt.lower():
            action = "run_simulation"
            observation = AVAILABLE_TOOLS[action]("Mumbai", 2.0)
            response = f"Agent Thought: {thought}\\nAction: {action}\\nObservation: {observation}\\nFinal Answer: Based on the simulation tool, Mumbai has a HIGH projected risk with a 2°C increase."
        elif "mumbai" in prompt.lower():
            action = "query_climate_db"
            observation = AVAILABLE_TOOLS[action]("Mumbai")
            response = f"Agent Thought: {thought}\\nAction: {action}\\nObservation: {observation}\\nFinal Answer: The historical temperature for Mumbai is 32°C."
        else:
            response = "Agent Thought: I don't have enough context or tools to answer this.\\nFinal Answer: I can only simulate or query data for Mumbai right now."
            
        self.memory.append({"role": "assistant", "content": response})
        return response
""",

    # 2. Developer Experience (DX) & CLI
    "Makefile": """# PRITHVI Developer Commands

.PHONY: up down test lint seed

up:
	@echo "Starting PRITHVI Docker infrastructure..."
	cd devops/docker && docker-compose up -d

down:
	@echo "Stopping PRITHVI Docker infrastructure..."
	cd devops/docker && docker-compose down

test:
	@echo "Running backend test suite..."
	pytest apps/backend/tests/

seed:
	@echo "Seeding PostGIS database..."
	python services/data-platform/etl.py

lint:
	@echo "Linting Python code..."
	flake8 apps/ packages/ services/
""",
    "cli/main.py": """import argparse
import sys
import subprocess

def main():
    parser = argparse.ArgumentParser(description="PRITHVI Developer CLI")
    subparsers = parser.add_subparsers(dest="command")
    
    # Status command
    status_parser = subparsers.add_parser("status", help="Check system status")
    
    # Test command
    test_parser = subparsers.add_parser("test", help="Run tests")
    
    args = parser.parse_args()
    
    if args.command == "status":
        print("🌍 PRITHVI CLI: System Status")
        print("Backend:  Waiting...")
        print("Database: Waiting...")
        print("Redis:    Waiting...")
        print("(Use 'make up' to start the system)")
    elif args.command == "test":
        print("Running tests via Makefile...")
        subprocess.run(["make", "test"])
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
""",

    # 3. Load & Performance Testing
    "devops/scripts/locustfile.py": """from locust import HttpUser, task, between

class PrithviLoadTest(HttpUser):
    wait_time = between(1, 5)

    @task(3)
    def test_health(self):
        self.client.get("/api/v1/health")

    @task(1)
    def test_forecast(self):
        # We assume auth is bypassed or we mock a token for load testing
        headers = {"Authorization": "Bearer mock_token_for_locust"}
        self.client.get("/api/v1/forecasts/1", headers=headers)
""",
    "docs/ADR/0004-agentic-architecture.md": """# ADR 0004: Agentic Reasoning vs Static RAG
## Context
The initial AI Copilot used a standard RAG pipeline (Retrieval-Augmented Generation). However, climate scientists need the AI to dynamically *execute* simulations rather than just fetch text.
## Options
1. **Static RAG**: Easy to build, but limited to fetching PDFs.
2. **ReAct Agent**: Can autonomously use Python tools (e.g., triggering the XGBoost model).
## Decision
We chose the **ReAct Agent** architecture. By equipping the LLM with tool-use capabilities, PRITHVI becomes a dynamic reasoning engine rather than just a smart search bar.
"""
}

def main():
    print("Executing Phase 7 Scaffold (Agentic AI & DX)...")
    for filepath, content in files_to_create.items():
        full_path = BASE_DIR / filepath
        full_path.parent.mkdir(parents=True, exist_ok=True)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Created: {filepath}")
        
    print("Phase 7 Scaffold Complete!")

if __name__ == "__main__":
    main()
