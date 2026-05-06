from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import asyncio
import json
import time
from datetime import datetime
import os
import shutil
from pathlib import Path

# Import your existing modules
import sys
sys.path.append(str(Path(__file__).parent))
from entropy_calc import file_entropy, calculate_entropy
from monitor import DirectoryMonitor
from intent_engine import calculate_risk

app = FastAPI(title="Ransomware Pre-Detection API")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
MONITOR_DIR = "monitored_files"
os.makedirs(MONITOR_DIR, exist_ok=True)

monitor = DirectoryMonitor()
monitoring_active = False
baseline_entropy: Dict[str, float] = {}
detection_history: List[Dict] = []
alert_log: List[Dict] = []

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except:
                pass

manager = ConnectionManager()

class MonitorConfig(BaseModel):
    window_seconds: float = 0.5
    ema_alpha: float = 0.7
    poll_interval: float = 0.1
    risk_threshold: int = 50

class SystemStatus(BaseModel):
    active: bool
    monitored_dir: str
    file_count: int
    uptime_seconds: float
    total_alerts: int

config = MonitorConfig()
start_time = time.time()

@app.get("/")
async def root():
    return {"message": "Ransomware Pre-Detection API", "status": "running"}

@app.get("/status", response_model=SystemStatus)
async def get_status():
    """Get current system status"""
    file_count = len([f for f in os.listdir(MONITOR_DIR) if os.path.isfile(os.path.join(MONITOR_DIR, f))])
    return SystemStatus(
        active=monitoring_active,
        monitored_dir=MONITOR_DIR,
        file_count=file_count,
        uptime_seconds=time.time() - start_time,
        total_alerts=len(alert_log)
    )

@app.post("/monitoring/start")
async def start_monitoring():
    """Start the monitoring system"""
    global monitoring_active, baseline_entropy
    
    if monitoring_active:
        raise HTTPException(status_code=400, detail="Monitoring already active")
    
    # Initialize baseline entropy
    baseline_entropy = {}
    for file in os.listdir(MONITOR_DIR):
        path = os.path.join(MONITOR_DIR, file)
        if os.path.isfile(path):
            baseline_entropy[path] = file_entropy(path)
    
    # Seed monitor snapshot
    monitor.count_changes(MONITOR_DIR)
    
    monitoring_active = True
    
    # Start background monitoring task
    asyncio.create_task(monitoring_loop())
    
    return {"status": "started", "message": "Monitoring system activated"}

@app.post("/monitoring/stop")
async def stop_monitoring():
    """Stop the monitoring system"""
    global monitoring_active
    
    if not monitoring_active:
        raise HTTPException(status_code=400, detail="Monitoring not active")
    
    monitoring_active = False
    return {"status": "stopped", "message": "Monitoring system deactivated"}

@app.get("/config", response_model=MonitorConfig)
async def get_config():
    """Get current configuration"""
    return config

@app.put("/config")
async def update_config(new_config: MonitorConfig):
    """Update monitoring configuration"""
    global config
    config = new_config
    return {"status": "updated", "config": config}

@app.get("/history")
async def get_history(limit: int = 100):
    """Get detection history"""
    return detection_history[-limit:]

@app.get("/alerts")
async def get_alerts(limit: int = 50):
    """Get alert log"""
    return alert_log[-limit:]

@app.post("/files/upload")
async def upload_file(file: UploadFile = File(...)):
    """Upload a file to the monitored directory"""
    file_path = os.path.join(MONITOR_DIR, file.filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    entropy = file_entropy(file_path)
    
    return {
        "filename": file.filename,
        "path": file_path,
        "size": os.path.getsize(file_path),
        "entropy": entropy,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/files")
async def list_files():
    """List all monitored files with their entropy values"""
    files = []
    for filename in os.listdir(MONITOR_DIR):
        path = os.path.join(MONITOR_DIR, filename)
        if os.path.isfile(path):
            files.append({
                "filename": filename,
                "path": path,
                "size": os.path.getsize(path),
                "entropy": file_entropy(path),
                "modified": datetime.fromtimestamp(os.path.getmtime(path)).isoformat()
            })
    return files

@app.delete("/files/{filename}")
async def delete_file(filename: str):
    """Delete a monitored file"""
    file_path = os.path.join(MONITOR_DIR, filename)
    
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="File not found")
    
    os.remove(file_path)
    return {"status": "deleted", "filename": filename}

@app.post("/reset")
async def reset_system():
    """Reset the entire system"""
    global monitoring_active, baseline_entropy, detection_history, alert_log
    
    monitoring_active = False
    baseline_entropy = {}
    detection_history = []
    alert_log = []
    monitor.reset()
    
    # Clear monitored files
    for file in os.listdir(MONITOR_DIR):
        file_path = os.path.join(MONITOR_DIR, file)
        if os.path.isfile(file_path):
            os.remove(file_path)
    
    return {"status": "reset", "message": "System reset successfully"}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket endpoint for real-time updates"""
    await manager.connect(websocket)
    try:
        while True:
            # Keep connection alive
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

async def monitoring_loop():
    """Background task for continuous monitoring"""
    global monitoring_active, baseline_entropy, detection_history, alert_log
    
    file_rate_ema = 0.0
    
    while monitoring_active:
        await asyncio.sleep(config.poll_interval)
        
        # Calculate current event rate
        current_rate = monitor.event_rate(config.window_seconds)
        file_rate_ema = config.ema_alpha * current_rate + (1 - config.ema_alpha) * file_rate_ema
        
        # Update monitor snapshots
        monitor.count_changes(MONITOR_DIR)
        
        # Calculate entropy changes
        entropy_change = 0
        file_entropies = {}
        
        for file in os.listdir(MONITOR_DIR):
            path = os.path.join(MONITOR_DIR, file)
            if os.path.isfile(path):
                new_entropy = file_entropy(path)
                old_entropy = baseline_entropy.get(path, new_entropy)
                entropy_change += abs(new_entropy - old_entropy)
                file_entropies[file] = new_entropy
        
        # Calculate risk score
        risk = calculate_risk(file_rate_ema, entropy_change)
        
        # Create data point
        data_point = {
            "timestamp": datetime.now().isoformat(),
            "rate": round(current_rate, 2),
            "rate_ema": round(file_rate_ema, 2),
            "entropy_change": round(entropy_change, 2),
            "risk": risk,
            "file_count": len(file_entropies),
            "file_entropies": {k: round(v, 2) for k, v in file_entropies.items()}
        }
        
        detection_history.append(data_point)
        
        # Check for alerts
        if risk >= config.risk_threshold:
            alert = {
                "timestamp": datetime.now().isoformat(),
                "risk": risk,
                "message": f"High risk detected: {risk}/100",
                "rate_ema": round(file_rate_ema, 2),
                "entropy_change": round(entropy_change, 2),
                "severity": "critical" if risk >= 80 else "high"
            }
            alert_log.append(alert)
            
            # Broadcast alert
            await manager.broadcast({
                "type": "alert",
                "data": alert
            })
        
        # Broadcast current status
        await manager.broadcast({
            "type": "update",
            "data": data_point
        })
        
        # Keep only last 1000 data points
        if len(detection_history) > 1000:
            detection_history = detection_history[-1000:]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
