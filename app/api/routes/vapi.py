"""
Vapi webhook endpoint.

Phase 1 (now): Log all incoming payloads to disk so we can inspect
Vapi's real payload structure before writing parsing logic.

Phase 2 (later): Parse end-of-call-report events into Call + 
UrgencyAssessment rows.
"""
import json
from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, Request

router = APIRouter(prefix="/vapi", tags=["vapi"])

# Where to save captured payloads for inspection
PAYLOAD_DIR = Path("vapi_payloads")
PAYLOAD_DIR.mkdir(exist_ok=True)


@router.post("/webhook")
async def vapi_webhook(request: Request):
    """
    Receive any webhook from Vapi.
    
    Capture mode: every payload written to disk as timestamped JSON.
    Once we know the real structure, this will route different event 
    types (end-of-call-report, function-call, status-update) to 
    handlers that save to DB.
    """
    payload = await request.json()
    
    event_type = payload.get("message", {}).get("type", "unknown")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = f"{timestamp}_{event_type}.json"
    
    filepath = PAYLOAD_DIR / filename
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    
    print(f"[VAPI WEBHOOK] {event_type} → {filepath}")
    return {"received": True}