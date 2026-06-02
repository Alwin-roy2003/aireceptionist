"""HTML page routes (server-rendered with Jinja2)."""
import bcrypt
import json
from datetime import datetime, timedelta, UTC
from typing import Optional

from fastapi import APIRouter, Depends, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app import models
from app.core.database import get_db
from app.core.security import create_access_token, decode_access_token, verify_password

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

COOKIE_NAME = "access_token"


def get_current_clinic(request: Request, db: Session) -> Optional[models.Clinic]:
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return None
    subject = decode_access_token(token)
    if not subject:
        return None
    return db.query(models.Clinic).filter(models.Clinic.id == subject).first()


def require_login(request: Request, db: Session = Depends(get_db)) -> models.Clinic:
    clinic = get_current_clinic(request, db)
    if not clinic:
        raise HTTPException(
            status_code=status.HTTP_302_FOUND, headers={"Location": "/login"}
        )
    return clinic


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {"error": None})


@router.post("/login")
async def login(
    request: Request,
    email: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    clinic = db.query(models.Clinic).filter(models.Clinic.email == email).first()
    if not clinic or not verify_password(password, clinic.hashed_password):
        return templates.TemplateResponse(
            request,
            "login.html",
            {"error": "Invalid email or password"},
            status_code=401,
        )
    token = create_access_token(subject=str(clinic.id))
    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24,
    )
    return response


@router.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html", {"error": None})


@router.post("/register")
async def register(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    doctor_alert_phone: str = Form(""),
    timezone: str = Form("Europe/Berlin"),
    db: Session = Depends(get_db),
):
    if len(password) < 8:
        return templates.TemplateResponse(
            request,
            "register.html",
            {"error": "Password must be at least 8 characters."},
            status_code=400,
        )

    existing = db.query(models.Clinic).filter(models.Clinic.email == email).first()
    if existing:
        return templates.TemplateResponse(
            request,
            "register.html",
            {"error": "A clinic with this email is already registered."},
            status_code=400,
        )

    hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
    clinic = models.Clinic(
        name=name,
        email=email,
        hashed_password=hashed,
        doctor_alert_phone=doctor_alert_phone or None,
        timezone=timezone or "Europe/Berlin",
        business_hours={},
    )
    db.add(clinic)
    db.commit()
    db.refresh(clinic)

    token = create_access_token(subject=str(clinic.id))
    response = RedirectResponse(url="/", status_code=302)
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        max_age=60 * 60 * 24,
    )
    return response


@router.post("/logout")
async def logout():
    response = RedirectResponse(url="/login", status_code=302)
    response.delete_cookie(COOKIE_NAME)
    return response


@router.get("/", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    range_filter: str = "today",
    clinic: models.Clinic = Depends(require_login),
    db: Session = Depends(get_db),
):
    now = datetime.now(UTC)
    if range_filter == "today":
        since = now.replace(hour=0, minute=0, second=0, microsecond=0)
    elif range_filter == "yesterday":
        since = now - timedelta(days=2)
    elif range_filter == "week":
        since = now - timedelta(days=7)
    else:
        since = now - timedelta(days=3650)

    calls = (
        db.query(models.Call)
        .filter(models.Call.clinic_id == clinic.id)
        .filter(models.Call.created_at >= since)
        .order_by(models.Call.created_at.desc())
        .all()
    )
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {"clinic": clinic, "calls": calls, "range_filter": range_filter},
    )


@router.get("/calls/{call_id}", response_class=HTMLResponse)
async def call_detail(
    request: Request,
    call_id: str,
    clinic: models.Clinic = Depends(require_login),
    db: Session = Depends(get_db),
):
    call = (
        db.query(models.Call)
        .filter(models.Call.id == call_id, models.Call.clinic_id == clinic.id)
        .first()
    )
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    return templates.TemplateResponse(
        request, "call_detail.html", {"clinic": clinic, "call": call}
    )


@router.post("/calls/{call_id}/contacted")
async def mark_contacted(
    call_id: str,
    clinic: models.Clinic = Depends(require_login),
    db: Session = Depends(get_db),
):
    call = (
        db.query(models.Call)
        .filter(models.Call.id == call_id, models.Call.clinic_id == clinic.id)
        .first()
    )
    if not call:
        raise HTTPException(status_code=404, detail="Call not found")
    call.contacted_at = datetime.now(UTC)
    db.commit()
    return RedirectResponse(url=f"/calls/{call_id}", status_code=302)


@router.get("/settings", response_class=HTMLResponse)
async def settings_page(
    request: Request,
    clinic: models.Clinic = Depends(require_login),
):
    return templates.TemplateResponse(
        request, "settings.html", {"clinic": clinic, "saved": False, "error": None}
    )


@router.post("/settings")
async def settings_save(
    request: Request,
    name: str = Form(...),
    doctor_alert_phone: str = Form(""),
    timezone: str = Form("Europe/Berlin"),
    business_hours_json: str = Form("{}"),
    clinic: models.Clinic = Depends(require_login),
    db: Session = Depends(get_db),
):
    try:
        business_hours = json.loads(business_hours_json) if business_hours_json.strip() else {}
    except json.JSONDecodeError:
        return templates.TemplateResponse(
            request,
            "settings.html",
            {"clinic": clinic, "saved": False, "error": "Invalid JSON for business hours"},
            status_code=400,
        )
    clinic.name = name
    clinic.doctor_alert_phone = doctor_alert_phone or None
    clinic.timezone = timezone
    clinic.business_hours = business_hours
    db.commit()
    db.refresh(clinic)
    return templates.TemplateResponse(
        request, "settings.html", {"clinic": clinic, "saved": True, "error": None}
    )