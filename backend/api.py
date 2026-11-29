from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field
from backend.history import initialize_database, save_scan, get_history
from backend.integration import scan_url
from engine.detector import analyze_message

app = FastAPI(
    title="Sentinel AI API",
    version="2.0.0",
    description="Unified message and URL scam detection API with ML, explainability and scan history."
)

class MessageRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=10000)

class URLRequest(BaseModel):
    url: str = Field(..., min_length=1, max_length=2048)

@app.on_event("startup")
def startup():
    initialize_database()

@app.get("/")
def home():
    return {"success": True, "service": "Sentinel AI", "version": "2.0.0", "status": "online"}

@app.get("/health")
def health():
    return {"success": True, "status": "healthy"}

@app.post("/scan/message")
def scan_message_api(request: MessageRequest):
    try:
        result = analyze_message(request.message)
        save_scan(request.message, "MESSAGE", result["verdict"], result["score"], result)
        return {"success": True, "scan_type": "MESSAGE", **result}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception:
        raise HTTPException(status_code=500, detail="Message analysis failed.")

@app.post("/scan/url")
def scan_url_api(request: URLRequest):
    try:
        result = scan_url(request.url)
        if result["classification"] == "Invalid":
            raise HTTPException(status_code=400, detail=result["indicators"])
        return {"success": True, "scan_type": "URL", **result}
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=500, detail="URL analysis failed.")

@app.get("/history")
def history(limit: int = Query(default=50, ge=1, le=500),
            scan_type: str | None = Query(default=None, pattern="^(MESSAGE|URL)$")):
    return {"success": True, "items": get_history(limit=limit, scan_type=scan_type)}
