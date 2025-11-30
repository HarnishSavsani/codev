# Codev - ADK Codelab Project

This project is a multi-agent code reviewer built using the Google Agent Development Kit (ADK).
It follows the patterns from the ADK codelab, including:

- Hierarchical agents
- Sequential, Parallel, and Loop patterns
- State persistence and observability
- Integration with Qdrant and Neo4j

## Setup

1.  Install dependencies:
    ```bash
    uv sync
    ```
2.  Configure `.env`:
    Copy `.env.sample` to `.env` and fill in your API keys.
3.  Run the project:
    ```bash
    adk web --reload_agents
    ```
    Or use the local runner:
    ```bash
    python local_runner.py
    ```
