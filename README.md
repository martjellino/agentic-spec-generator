# AI-Driven Technical Spec Generator

This is an agentic workflow that uses FastAPI, Celery, and OpenAI to transform high-level feature ideas into detailed technical specifications.

## Prerequisites

1.  **Python 3.9+**
2.  **uv**: Fast Python package installer and resolver.
    - Installation: `curl -LsSf https://astral.sh/uv/install.sh | sh` (or `powershell -c "irm https://astral.sh/uv/install.ps1 | iex"`)
3.  **Redis**: Required for Celery.
    - If using Docker: `docker run -d -p 6379:6379 redis`
4.  **OpenAI API Key**: Set in `.env`.

## Setup

1.  Clone the repository.
2.  Configure environment:
    ```bash
    cp .env.example .env
    # Add your OPENAI_API_KEY to .env
    ```
3.  Install dependencies and create virtualenv (automatic with uv):
    ```bash
    uv pip install -r requirements.txt
    ```

## Running the Application

You can use the provided `Makefile` for convenience:

### 1. Run the FastAPI Server
```bash
make run
# or: uv run uvicorn main:app --reload
```

### 2. Run the Celery Worker (Windows)
```bash
make worker
# or: uv run celery -A celery_app worker --loglevel=info -P solo
```

## How to Use

1.  **Start a Task**:
    Send a `POST` request to `/tasks/generate-spec` with your feature idea:
    ```json
    {
      "idea": "A real-time collaborative code editor with AI pair programming"
    }
    ```
    You will receive a `task_id`.

2.  **Check Status and Get Results**:
    Send a `GET` request to `/tasks/{task_id}`.
    While processing, the status will be `PENDING` or `STARTED`. Once complete, it will be `SUCCESS`, and the `result` field will containing the full `final_specification`.

## Workflow Steps

The workflow follows 5 agentic steps:
1.  **Requirements Analysis**: Refines the rough idea into structured requirements. (PM Agent)
2.  **System Design**: Blueprints the technical architecture. (Architect Agent)
3.  **Data Modeling**: Defines database schemas and relationships. (Data Agent)
4.  **Implementation Roadmap**: Phases out the development process. (Senior Developer Agent)
5.  **Final Review**: Polishes and formats the final document. (Reviewer Agent)

### Why these work well:
*   **Step 1 (PM Agent)**: Will break these into specific User Stories and MVP scope.
*   **Step 2 (Architect Agent)**: Will decide between WebSockets vs. Polling or Microservices vs. Monolith.
*   **Step 3 (Data Agent)**: Will design the many-to-many relationships and indexing strategies.
*   **Step 4 (Senior Developer Agent)**: Will give you a week-by-week implementation plan.
*   **Step 5 (Reviewer Agent)**: Will make sure the whole document reads like a professional technical design document (TDD).
