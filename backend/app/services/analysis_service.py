from dataclasses import asdict
from ai.pipeline import run_analysis_pipeline
from ai.services.conflict_detection import detect_cross_document_conflicts
from ai.services.llm_service import get_ai_provider_status
from backend.app.schemas.request import AnalyzeRequest, ScopeCheckRequest
from backend.app.schemas.response import AnalyzeResponse, ScopeCheckResponse

def analyze_project_text(payload: AnalyzeRequest) -> AnalyzeResponse:
    result = run_analysis_pipeline(payload.project_name, payload.raw_text)
    raw_conflicts = detect_cross_document_conflicts(
        [{"filename": "Client Sources", "content": payload.raw_text}]
    )
    formatted_conflicts = [
        {
            **c,
            "statement_a": c.get("quote_a", ""),
            "statement_b": c.get("quote_b", ""),
            "severity": str(c.get("severity", "high")).lower(),
        }
        for c in raw_conflicts
    ]
    return AnalyzeResponse(
        project_name=result.project_name,
        requirements=[asdict(r) for r in result.requirements],
        clarification_questions=[asdict(q) for q in result.clarification_questions],
        project_brief=result.project_brief,
        missing_areas=result.missing_areas,
        conflicts=formatted_conflicts,
        analysis_mode=get_ai_provider_status()["mode"],
    )

def evaluate_scope_creep(payload: ScopeCheckRequest) -> ScopeCheckResponse:
    req_lower = payload.new_request.lower()
    existing_blob = " ".join(payload.confirmed_requirements).lower()
    in_scope = any(word in existing_blob for word in req_lower.split() if len(word) > 5)
    hours = 8 if in_scope else 24
    return ScopeCheckResponse(
        classification="in_scope" if in_scope else "out_of_scope",
        estimated_hours=hours,
        estimated_addon_cost=round(hours * payload.hourly_rate, 2),
        reasoning=(
            "Matches existing confirmed scope keywords."
            if in_scope
            else "Introduces net-new capability not covered in confirmed requirements."
        ),
    )
