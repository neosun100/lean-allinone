#!/usr/bin/env python3
"""
Lean API Server - FastAPI with WebSocket support
"""
import os
import json
import asyncio
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect, UploadFile, File, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel

from gpu_manager import GPUManager

# Config
LEAN_LAUNCHER = os.getenv("LEAN_LAUNCHER", "/Lean/Launcher/bin/Debug/QuantConnect.Lean.Launcher.dll")
DATA_FOLDER = os.getenv("LEAN_DATA_FOLDER", "/Lean/Data")
RESULTS_FOLDER = os.getenv("LEAN_RESULTS_FOLDER", "/Lean/Results")
ALGORITHMS_FOLDER = os.getenv("LEAN_ALGORITHMS_FOLDER", "/Lean/Algorithms")

# State
active_jobs: Dict[str, Dict] = {}
ws_clients: List[WebSocket] = []
gpu_manager = GPUManager()

@asynccontextmanager
async def lifespan(app: FastAPI):
    gpu_manager.initialize()
    yield
    for job_id in list(active_jobs.keys()):
        if active_jobs[job_id].get("process"):
            active_jobs[job_id]["process"].terminate()

app = FastAPI(
    title="Lean Engine API",
    description="REST API for QuantConnect Lean Algorithmic Trading Engine",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Models
class BacktestRequest(BaseModel):
    algorithm_name: str
    algorithm_language: str = "Python"  # Python or CSharp
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    cash: float = 100000
    parameters: Dict[str, Any] = {}

class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: float = 0
    message: str = ""
    started_at: Optional[str] = None
    completed_at: Optional[str] = None
    gpu_id: Optional[int] = None

# Endpoints
@app.get("/health")
async def health():
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/api/gpu/status")
async def gpu_status():
    """Get GPU status and auto-select best GPU"""
    return gpu_manager.get_status()

@app.get("/api/gpu/select")
async def select_gpu():
    """Auto-select GPU with least memory usage"""
    gpu_id = gpu_manager.select_best_gpu()
    return {"selected_gpu": gpu_id, "status": gpu_manager.get_gpu_info(gpu_id) if gpu_id is not None else None}

@app.get("/api/algorithms")
async def list_algorithms():
    """List available algorithms"""
    algorithms = []
    algo_path = Path(ALGORITHMS_FOLDER)
    if algo_path.exists():
        for f in algo_path.glob("**/*.py"):
            algorithms.append({"name": f.stem, "path": str(f.relative_to(algo_path)), "language": "Python"})
        for f in algo_path.glob("**/*.cs"):
            algorithms.append({"name": f.stem, "path": str(f.relative_to(algo_path)), "language": "CSharp"})
    return {"algorithms": algorithms}

@app.post("/api/algorithms/upload")
async def upload_algorithm(file: UploadFile = File(...)):
    """Upload algorithm file"""
    algo_path = Path(ALGORITHMS_FOLDER) / file.filename
    algo_path.parent.mkdir(parents=True, exist_ok=True)
    content = await file.read()
    algo_path.write_bytes(content)
    return {"message": "Uploaded", "path": str(algo_path)}

@app.post("/api/backtest", response_model=JobStatus)
async def start_backtest(request: BacktestRequest, background_tasks: BackgroundTasks):
    """Start a backtest job"""
    job_id = f"bt_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
    
    # Select GPU
    gpu_id = gpu_manager.select_best_gpu() if os.getenv("GPU_AUTO_SELECT", "true").lower() == "true" else None
    
    job = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0,
        "message": "Initializing...",
        "started_at": datetime.utcnow().isoformat(),
        "completed_at": None,
        "gpu_id": gpu_id,
        "request": request.dict()
    }
    active_jobs[job_id] = job
    
    background_tasks.add_task(run_backtest, job_id, request, gpu_id)
    return JobStatus(**job)

async def run_backtest(job_id: str, request: BacktestRequest, gpu_id: Optional[int]):
    """Run backtest in background"""
    job = active_jobs[job_id]
    job["status"] = "running"
    job["message"] = "Running backtest..."
    await broadcast_job_update(job)
    
    try:
        env = os.environ.copy()
        if gpu_id is not None:
            env["CUDA_VISIBLE_DEVICES"] = str(gpu_id)
        
        # Build config
        config = {
            "algorithm-type-name": request.algorithm_name,
            "algorithm-language": request.algorithm_language,
            "data-folder": DATA_FOLDER,
            "results-destination-folder": f"{RESULTS_FOLDER}/{job_id}",
        }
        if request.start_date:
            config["start-date"] = request.start_date
        if request.end_date:
            config["end-date"] = request.end_date
        
        config_path = f"/tmp/{job_id}_config.json"
        with open(config_path, "w") as f:
            json.dump(config, f)
        
        process = await asyncio.create_subprocess_exec(
            "dotnet", LEAN_LAUNCHER, "--config", config_path,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            env=env
        )
        job["process"] = process
        
        stdout, stderr = await process.communicate()
        
        if process.returncode == 0:
            job["status"] = "completed"
            job["progress"] = 100
            job["message"] = "Backtest completed successfully"
        else:
            job["status"] = "failed"
            job["message"] = stderr.decode()[:500]
        
    except Exception as e:
        job["status"] = "failed"
        job["message"] = str(e)
    
    job["completed_at"] = datetime.utcnow().isoformat()
    job.pop("process", None)
    await broadcast_job_update(job)

@app.get("/api/jobs")
async def list_jobs():
    """List all jobs"""
    return {"jobs": [{k: v for k, v in j.items() if k != "process"} for j in active_jobs.values()]}

@app.get("/api/jobs/{job_id}", response_model=JobStatus)
async def get_job(job_id: str):
    """Get job status"""
    if job_id not in active_jobs:
        raise HTTPException(404, "Job not found")
    job = {k: v for k, v in active_jobs[job_id].items() if k != "process"}
    return JobStatus(**job)

@app.delete("/api/jobs/{job_id}")
async def cancel_job(job_id: str):
    """Cancel a running job"""
    if job_id not in active_jobs:
        raise HTTPException(404, "Job not found")
    job = active_jobs[job_id]
    if job.get("process"):
        job["process"].terminate()
    job["status"] = "cancelled"
    job["completed_at"] = datetime.utcnow().isoformat()
    return {"message": "Job cancelled"}

@app.get("/api/results/{job_id}")
async def get_results(job_id: str):
    """Get backtest results"""
    results_path = Path(RESULTS_FOLDER) / job_id
    if not results_path.exists():
        raise HTTPException(404, "Results not found")
    
    results = {}
    for f in results_path.glob("*.json"):
        results[f.stem] = json.loads(f.read_text())
    return results

# WebSocket
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    ws_clients.append(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            if msg.get("type") == "subscribe_job":
                job_id = msg.get("job_id")
                if job_id in active_jobs:
                    await websocket.send_json(active_jobs[job_id])
    except WebSocketDisconnect:
        ws_clients.remove(websocket)

async def broadcast_job_update(job: dict):
    """Broadcast job update to all WebSocket clients"""
    data = {k: v for k, v in job.items() if k != "process"}
    for client in ws_clients:
        try:
            await client.send_json(data)
        except:
            pass

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
