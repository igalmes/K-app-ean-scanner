import os
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from backend.sheets_handler import SheetsHandler

app = FastAPI(
    title="K-App EAN Scanner API",
    description="Python API to scan EAN barcodes and save them to Google Sheets",
    version="1.0.0"
)

# Enable CORS for local network and frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows requests from devices on the local network (Wi-Fi)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Sheets Handler
sheets_handler = SheetsHandler()

# Pydantic models for request validation
class ScanRequest(BaseModel):
    ean: str = Field(..., min_length=3, max_length=20, description="The scanned barcode EAN number")
    device: str = Field("Web Browser", description="Identifier of the scanning device or browser")

# API Endpoints
@app.post("/api/scan", summary="Record a scanned EAN")
async def record_scan(request: ScanRequest):
    # Basic EAN validation (checking digit characters)
    ean_clean = request.ean.strip()
    if not ean_clean.isdigit():
        raise HTTPException(
            status_code=400, 
            detail="Invalid EAN format. The barcode must contain only digits."
        )
    
    try:
        result = sheets_handler.append_scan(ean=ean_clean, device_info=request.device)
        return {"status": "success", "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/scans", summary="Retrieve recent scans")
async def get_scans(limit: int = 15):
    try:
        scans = sheets_handler.get_recent_scans(limit=limit)
        return {"status": "success", "scans": scans}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/status", summary="Check connection status (Demo vs Production)")
async def get_status():
    return {
        "demo_mode": sheets_handler.demo_mode,
        "sheet_id": sheets_handler.sheet_id or "Not Configured",
        "sheet_name": sheets_handler.sheet_name,
        "credentials_found": os.path.exists(sheets_handler.credentials_path),
        "status_message": "Running in DEMO MODE (local memory)" if sheets_handler.demo_mode else "Connected to Google Sheets"
    }

@app.post("/api/reconnect", summary="Retry connection to Google Sheets (use after updating .env)")
async def reconnect():
    sheets_handler._initialize_connection()
    return {
        "status": "reconnected",
        "demo_mode": sheets_handler.demo_mode,
        "status_message": "Running in DEMO MODE (local memory)" if sheets_handler.demo_mode else "Connected to Google Sheets"
    }

# Serve frontend static files
# Place static mounts AFTER API endpoints so they don't override /api paths
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")

if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

    @app.get("/")
    async def read_index():
        return FileResponse(os.path.join(frontend_dir, "index.html"))
else:
    @app.get("/")
    async def read_index():
        return {"message": "API is running. Frontend folder not found. Please create 'frontend' folder."}
