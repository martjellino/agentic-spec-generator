from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional, Dict
from celery_app import celery_app
from tasks import run_agentic_workflow

app = FastAPI(
    title="AI-Driven Technical Spec Generator",
    description="A 5-step agentic workflow to generate technical specs from feature ideas."
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root endpoint to serve index.html if it exists
@app.get("/", response_class=HTMLResponse)
async def read_root():
    try:
        with open("static/index.html", "r") as f:
            return f.read()
    except FileNotFoundError:
        return "<h1>AI Spec Generator API is running.</h1><p>Static frontend not found in /static/index.html</p>"

# Serve static files
app.mount("/static", StaticFiles(directory="static"), name="static")

class FeatureRequest(BaseModel):
    idea: str

class TaskStatus(BaseModel):
    task_id: str
    status: str
    result: Optional[Dict] = None

@app.post("/tasks/generate-spec", response_model=TaskStatus)
async def create_spec_task(request: FeatureRequest):
    """Trigger the 5-step agentic workflow."""
    if not request.idea:
        raise HTTPException(status_code=400, detail="Feature idea cannot be empty.")
    
    async_result = run_agentic_workflow(request.idea)
    return TaskStatus(task_id=async_result.id, status="PENDING")

@app.get("/tasks/{task_id}", response_model=TaskStatus)
async def get_task_status(task_id: str):
    """Check the status and result of the workflow."""
    res = celery_app.AsyncResult(task_id)
    
    status = res.status
    result = None
    
    if res.ready():
        result = res.result
        
    return TaskStatus(task_id=task_id, status=status, result=result)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
