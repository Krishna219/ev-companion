# EV Companion

**Multi-Agent Electric Vehicle Ownership & Technical Assistance System**

EV Companion is an AI-powered application designed to help electric vehicle owners understand ownership costs, charging, range, battery care and common technical issues.

## Core Capabilities

- EV ownership and cost calculations
- Charging and range intelligence
- Battery and maintenance knowledge
- Basic technical troubleshooting
- Retrieval-Augmented Generation (RAG)
- Multi-agent orchestration

## Architecture

- Python
- LangGraph
- LangChain
- FastAPI
- Streamlit
- SQLite
- FAISS

## Agent Architecture

1. EV Coordinator Agent
2. Ownership Agent
3. Technical Assistance Agent

## Development Principles

- Provider-independent LLM integration
- Deterministic Python calculation tools
- Evidence-grounded responses
- Modular and testable implementation
- Public-data-only development

## Status

Under active development.

## Setup

Python 3.12 or later recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Configure environment variables using `.env.example` as a reference.
