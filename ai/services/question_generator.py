from typing import List, Dict, Any
from ai.models.requirement import RequirementItem, ClarificationQuestion

CATEGORIES = [
    "Functional requirements", "UI/UX requirements", "Technical requirements",
    "Security requirements", "Budget", "Timeline", "Integrations"
]

def generate_clarification_questions(
    requirements: List[Dict[str, Any]],
    conflicts: List[Dict[str, Any]],
    existing_questions: List[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """Generate deduplicated, categorised, prioritised clarification questions."""
    existing_norm = {q.get("question", "").strip().lower() for q in (existing_questions or [])}
    out: List[Dict[str, Any]] = []

    def add_q(question: str, category: str, priority: str, why: str, req_ref: str = ""):
        norm = question.strip().lower()
        if norm in existing_norm:
            return
        existing_norm.add(norm)
        out.append({
            "id": f"Q-{len(out)+1:02d}",
            "question": question,
            "category": category if category in CATEGORIES else "Functional requirements",
            "priority": priority,
            "why_needed": why,
            "original_requirement": req_ref,
            "status": "Pending",
            "client_answer": "",
            "client_decision": "",
            "client_comments": "",
            "decided_at": None
        })

    for c in conflicts:
        add_q(
            question=f"Resolve contradiction: {c.get('title')}. Which instruction governs Version 1.0?",
            category="Integrations" if "integration" in c.get("title", "").lower() else "Functional requirements",
            priority="Critical",
            why=c.get("explanation", "Contradictory statements block baseline approval."),
            req_ref=f"{c.get('quote_a', '')} vs. {c.get('quote_b', '')}"
        )

    for r in requirements:
        status = (r.get("status") or "").lower()
        title = r.get("title") or r.get("description") or ""
        low = title.lower()
        if status == "unclear":
            cat = "UI/UX requirements" if any(k in low for k in ("modern", "easy", "fast", "clean")) else "Functional requirements"
            add_q(
                question=f'Please define measurable acceptance criteria for: "{title}"',
                category=cat,
                priority="High",
                why="Vague or subjective wording cannot be objectively verified during QA.",
                req_ref=r.get("quote") or title
            )
        elif status == "missing":
            cat = "Budget" if "budget" in low else "Timeline" if "deadline" in low or "timeline" in low else "Security requirements" if "security" in low or "auth" in low else "Technical requirements"
            add_q(
                question=f"Missing critical scope detail: {title}. Can you confirm your requirement?",
                category=cat,
                priority="High" if cat in ("Budget", "Timeline", "Security requirements") else "Medium",
                why="Omitted details frequently trigger mid-project rework and scope creep.",
                req_ref=title
            )
    return out


def generate_questions(
    items: List[RequirementItem], missing_areas: List[str]
) -> List[ClarificationQuestion]:
    req_dicts = [
        {
            "title": r.title,
            "description": r.description,
            "status": r.status,
            "quote": r.evidence_quote,
        }
        for r in items
    ] + [
        {
            "title": area,
            "description": area,
            "status": "missing",
            "quote": "",
        }
        for area in missing_areas
    ]
    raw_qs = generate_clarification_questions(req_dicts, conflicts=[])
    return [
        ClarificationQuestion(
            category=q["category"],
            question=q["question"],
            priority=q["priority"].lower(),
        )
        for q in raw_qs
    ]
