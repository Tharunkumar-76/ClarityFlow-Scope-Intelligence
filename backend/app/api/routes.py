import json
import secrets
import uuid
import datetime as dt
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from ..db.database import get_db
from ..db import models
import sys, os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
from ai.services.conflict_detection import detect_cross_document_conflicts
from ai.services.question_generator import generate_clarification_questions
from ai.services.scope_comparison import assess_scope_change, compare_baselines
from ai.services.llm_service import get_ai_provider_status
from ..schemas.request import AnalyzeRequest, ScopeCheckRequest
from ..schemas.response import AnalyzeResponse, ScopeCheckResponse
from ..services.analysis_service import analyze_project_text, evaluate_scope_creep

router = APIRouter(prefix="/api/v1", tags=["clarityflow"])
ALLOWED_EXTS = {".pdf", ".docx", ".txt", ".csv", ".md", ".json"}

class ProjectCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    client_name: str = Field(..., min_length=2, max_length=200)
    description: str = ""
    currency: str = "USD"
    hourly_rate: float = 85.0
    hours_per_day: float = 6.0

class DocumentUpload(BaseModel):
    filename: str = Field(..., min_length=1)
    content: str = Field(..., min_length=3)

class ConflictStatusUpdate(BaseModel):
    status: str = Field(..., pattern="^(Open|Under Review|Resolved|Dismissed)$")
    resolution_reason: str = ""

class PortalDecisionSubmit(BaseModel):
    question_id: str
    client_name: str = Field(..., min_length=1)
    answer: str = Field(..., min_length=1)
    decision: str = Field(..., pattern="^(Approved|Rejected)$")
    comments: str = ""

class BaselineCreate(BaseModel):
    version: str = "V1.0"
    requirements: List[dict]

class BaselineApprove(BaseModel):
    approved_by: str = Field(..., min_length=2)

class ChangeRequestSubmit(BaseModel):
    request_text: str = Field(..., min_length=3)

class ChangeRequestApprove(BaseModel):
    approved_by: str = Field(..., min_length=2)
    estimated_hours: Optional[float] = None
    estimated_days: Optional[float] = None
    promote_version: str = "V1.1"

@router.get("/health")
def health():
    return {"status": "ok", "ai_engine": get_ai_provider_status()}

@router.post("/analyze", response_model=AnalyzeResponse)
def analyze_text(payload: AnalyzeRequest):
    return analyze_project_text(payload)

@router.post("/scope-check", response_model=ScopeCheckResponse)
def scope_check(payload: ScopeCheckRequest):
    return evaluate_scope_creep(payload)

@router.post("/projects")
def create_project(payload: ProjectCreate, db: Session = Depends(get_db)):
    pid = f"prj_{uuid.uuid4().hex[:8]}"
    token = f"cf_{secrets.token_urlsafe(12)}"
    prj = models.Project(
        id=pid, name=payload.name.strip(), client_name=payload.client_name.strip(),
        description=payload.description.strip(), currency=payload.currency,
        hourly_rate=payload.hourly_rate, hours_per_day=payload.hours_per_day,
        portal_token=token
    )
    db.add(prj)
    db.add(models.ProjectActivity(id=f"act_{uuid.uuid4().hex[:8]}", project_id=pid, actor="Project Manager", action=f"Created project {prj.name}"))
    db.commit()
    return {"id": prj.id, "name": prj.name, "client_name": prj.client_name, "portal_token": prj.portal_token}

@router.post("/projects/{project_id}/documents")
def upload_document(project_id: str, payload: DocumentUpload, db: Session = Depends(get_db)):
    prj = db.query(models.Project).filter_by(id=project_id).first()
    if not prj:
        raise HTTPException(status_code=404, detail="Project not found")
    ext = os.path.splitext(payload.filename.lower())[1]
    if ext not in ALLOWED_EXTS:
        raise HTTPException(status_code=400, detail=f"Unsupported file format '{ext}'. Allowed: {sorted(ALLOWED_EXTS)}")
    doc = models.Document(id=f"doc_{uuid.uuid4().hex[:8]}", project_id=project_id, filename=payload.filename, content=payload.content)
    db.add(doc)
    db.commit()
    return {"id": doc.id, "filename": doc.filename, "length": len(doc.content)}

@router.post("/projects/{project_id}/analyze")
def analyze_project(project_id: str, db: Session = Depends(get_db)):
    prj = db.query(models.Project).filter_by(id=project_id).first()
    if not prj:
        raise HTTPException(status_code=404, detail="Project not found")
    docs = [{"filename": d.filename, "content": d.content} for d in prj.documents]
    if not docs:
        raise HTTPException(status_code=400, detail="Upload at least one client document before running analysis.")

    # Detect cross-document conflicts
    detected = detect_cross_document_conflicts(docs)
    db.query(models.Conflict).filter_by(project_id=project_id).delete()
    saved_conflicts = []
    for c in detected:
        row = models.Conflict(
            id=f"{project_id}_{c['id']}", project_id=project_id, title=c["title"], severity=c["severity"],
            requirement_a=c["requirement_a"], requirement_b=c["requirement_b"],
            source_a=c["source_a"], source_b=c["source_b"], quote_a=c["quote_a"], quote_b=c["quote_b"],
            explanation=c["explanation"], status="Open"
        )
        db.add(row)
        saved_conflicts.append(c)

    # Extract sample requirement candidates & vague items
    reqs = []
    for idx, d in enumerate(docs, 1):
        low = d["content"].lower()
        if any(w in low for w in ("modern", "fast", "easy to use")):
            reqs.append({"code": f"REQ-{idx:02d}U", "title": "Performance & UX quality ('modern, fast, easy to use')", "status": "Unclear", "quote": d["content"][:160], "source_doc": d["filename"]})
        reqs.append({"code": f"REQ-{idx:02d}", "title": d["content"][:90].strip(), "status": "Confirmed", "quote": d["content"][:160], "source_doc": d["filename"]})

    existing_q = [{"question": q.question} for q in prj.questions]
    new_qs = generate_clarification_questions(reqs, saved_conflicts, existing_q)
    for q in new_qs:
        db.add(models.ClarificationQuestion(
            id=f"q_{uuid.uuid4().hex[:8]}", project_id=project_id, question=q["question"],
            category=q["category"], priority=q["priority"], why_needed=q["why_needed"],
            original_requirement=q["original_requirement"], status="Pending"
        ))
    db.commit()
    return {
        "ai_engine": get_ai_provider_status(),
        "conflicts": saved_conflicts,
        "new_questions_count": len(new_qs),
        "total_questions": db.query(models.ClarificationQuestion).filter_by(project_id=project_id).count()
    }

@router.patch("/projects/{project_id}/conflicts/{conflict_id}")
def update_conflict_status(project_id: str, conflict_id: str, payload: ConflictStatusUpdate, db: Session = Depends(get_db)):
    row = db.query(models.Conflict).filter_by(id=conflict_id, project_id=project_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Conflict not found")
    row.status = payload.status
    row.resolution_reason = payload.resolution_reason
    db.commit()
    return {"id": row.id, "status": row.status, "resolution_reason": row.resolution_reason}

@router.get("/portal/{portal_token}")
def get_client_portal(portal_token: str, db: Session = Depends(get_db)):
    prj = db.query(models.Project).filter_by(portal_token=portal_token).first()
    if not prj:
        raise HTTPException(status_code=403, detail="Unauthorized or invalid client portal link.")
    return {
        "project_name": prj.name,
        "client_name": prj.client_name,
        "description": prj.description,
        "questions": [
            {
                "id": q.id, "question": q.question, "category": q.category, "priority": q.priority,
                "why_needed": q.why_needed, "original_requirement": q.original_requirement,
                "status": q.status, "client_answer": q.client_answer, "client_decision": q.client_decision,
                "decided_at": q.decided_at.isoformat() if q.decided_at else None
            }
            for q in prj.questions
        ]
    }

@router.post("/portal/{portal_token}/decisions")
def submit_client_decision(portal_token: str, payload: PortalDecisionSubmit, db: Session = Depends(get_db)):
    prj = db.query(models.Project).filter_by(portal_token=portal_token).first()
    if not prj:
        raise HTTPException(status_code=403, detail="Unauthorized client portal token.")
    q = db.query(models.ClarificationQuestion).filter_by(id=payload.question_id, project_id=prj.id).first()
    if not q:
        raise HTTPException(status_code=404, detail="Question not found in this project.")
    q.client_answer = payload.answer.strip()
    q.client_decision = payload.decision
    q.client_comments = payload.comments.strip()
    q.decided_by = payload.client_name.strip()
    q.status = payload.decision
    q.decided_at = dt.datetime.now(dt.timezone.utc)
    db.add(models.ProjectActivity(
        id=f"act_{uuid.uuid4().hex[:8]}", project_id=prj.id, actor=payload.client_name.strip(),
        action=f"Client {payload.decision.lower()} clarification '{q.question[:60]}'"
    ))
    db.commit()
    return {"question_id": q.id, "status": q.status, "decided_at": q.decided_at.isoformat()}

@router.post("/projects/{project_id}/baselines")
def create_baseline(project_id: str, payload: BaselineCreate, db: Session = Depends(get_db)):
    prj = db.query(models.Project).filter_by(id=project_id).first()
    if not prj:
        raise HTTPException(status_code=404, detail="Project not found")
    row = models.ScopeBaseline(
        id=f"bl_{uuid.uuid4().hex[:8]}", project_id=project_id, version=payload.version,
        status="Draft", requirements_json=json.dumps(payload.requirements)
    )
    db.add(row)
    db.commit()
    return {"id": row.id, "version": row.version, "status": row.status}

@router.post("/projects/{project_id}/baselines/{baseline_id}/approve")
def approve_baseline(project_id: str, baseline_id: str, payload: BaselineApprove, db: Session = Depends(get_db)):
    row = db.query(models.ScopeBaseline).filter_by(id=baseline_id, project_id=project_id).first()
    if not row:
        raise HTTPException(status_code=404, detail="Baseline not found")
    row.status = "Approved"
    row.approved_by = payload.approved_by.strip()
    row.approved_at = dt.datetime.now(dt.timezone.utc)
    db.commit()
    return {"id": row.id, "version": row.version, "status": row.status, "approved_by": row.approved_by}

@router.post("/projects/{project_id}/change-requests")
def submit_change_request(project_id: str, payload: ChangeRequestSubmit, db: Session = Depends(get_db)):
    prj = db.query(models.Project).filter_by(id=project_id).first()
    if not prj:
        raise HTTPException(status_code=404, detail="Project not found")
    approved = db.query(models.ScopeBaseline).filter_by(project_id=project_id, status="Approved").order_by(models.ScopeBaseline.approved_at.desc()).first()
    if not approved:
        raise HTTPException(status_code=400, detail="Approve a scope baseline before evaluating change requests.")
    base_reqs = json.loads(approved.requirements_json or "[]")
    impact = assess_scope_change(base_reqs, payload.request_text, prj.hourly_rate, prj.hours_per_day)
    cr = models.ChangeRequest(
        id=f"cr_{uuid.uuid4().hex[:8]}", project_id=project_id, request_text=payload.request_text.strip(),
        classification=impact["classification"], explanation=impact["explanation"],
        estimated_hours=impact["estimated_hours"], estimated_days=impact["estimated_days"],
        estimated_cost=impact["estimated_cost"], assumptions_json=json.dumps(impact["assumptions"]),
        approval_status="Pending Approval"
    )
    db.add(cr)
    db.commit()
    return {"id": cr.id, **impact, "approval_status": cr.approval_status}

@router.post("/projects/{project_id}/change-requests/{cr_id}/approve")
def approve_change_request(project_id: str, cr_id: str, payload: ChangeRequestApprove, db: Session = Depends(get_db)):
    cr = db.query(models.ChangeRequest).filter_by(id=cr_id, project_id=project_id).first()
    if not cr:
        raise HTTPException(status_code=404, detail="Change request not found")
    if payload.estimated_hours is not None:
        cr.estimated_hours = payload.estimated_hours
    if payload.estimated_days is not None:
        cr.estimated_days = payload.estimated_days
    cr.approval_status = "Approved"
    cr.approved_by = payload.approved_by.strip()
    cr.approved_at = dt.datetime.now(dt.timezone.utc)

    latest = db.query(models.ScopeBaseline).filter_by(project_id=project_id, status="Approved").order_by(models.ScopeBaseline.approved_at.desc()).first()
    old_reqs = json.loads(latest.requirements_json or "[]") if latest else []
    new_reqs = old_reqs + [{"code": f"REQ-CR-{len(old_reqs)+1}", "title": cr.request_text, "description": cr.explanation}]
    promoted = models.ScopeBaseline(
        id=f"bl_{uuid.uuid4().hex[:8]}", project_id=project_id, version=payload.promote_version,
        status="Approved", approved_by=payload.approved_by.strip(), approved_at=dt.datetime.now(dt.timezone.utc),
        requirements_json=json.dumps(new_reqs)
    )
    db.add(promoted)
    db.commit()
    return {
        "change_request_id": cr.id, "approval_status": cr.approval_status,
        "new_baseline_version": promoted.version, "diff": compare_baselines(old_reqs, new_reqs)
    }
