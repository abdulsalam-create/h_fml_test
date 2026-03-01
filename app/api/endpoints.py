import json
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Response
from sqlalchemy.orm import Session
from app.core.db import get_db
from app.models.database import Project, Target, Scan, Finding
from app.services.parsers import ParserFactory
from app.services.analyzer import AnalyzerService
from app.services.guardrails import EthicalGuardrail
from app.services.reporter import ReporterService
from pydantic import BaseModel

router = APIRouter()

# Schemas
class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None

class TargetCreate(BaseModel):
    project_id: int
    identifier: str
    type: str

class FindingResponse(BaseModel):
    id: int
    scan_id: int
    title: str
    description: Optional[str] = None
    severity: Optional[str] = None
    type: Optional[str] = None
    status: Optional[str] = None
    bounty_value_estimate: Optional[str] = None
    validation_steps: Optional[List[str]] = None

    class Config:
        orm_mode = True

class FeedbackRequest(BaseModel):
    is_false_positive: bool
    comments: str

# Endpoints
@router.post("/projects", response_model=Dict[str, Any])
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    db_project = Project(name=project.name, description=project.description)
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return {"id": db_project.id, "name": db_project.name}

@router.post("/targets", response_model=Dict[str, Any])
def create_target(target: TargetCreate, db: Session = Depends(get_db)):
    db_target = Target(project_id=target.project_id, identifier=target.identifier, type=target.type)
    db.add(db_target)
    db.commit()
    db.refresh(db_target)
    return {"id": db_target.id, "identifier": db_target.identifier}

@router.post("/scans/upload")
async def upload_scan(
    project_id: int = Form(...),
    target_id: int = Form(...),
    tool: str = Form(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    try:
        content = await file.read()
        raw_data = content.decode("utf-8")

        # Validate that the target belongs to the provided project
        target = db.query(Target).filter(Target.id == target_id).first()
        if not target:
            raise HTTPException(status_code=404, detail="Target not found")
        if target.project_id != project_id:
            raise HTTPException(status_code=400, detail="Target does not belong to the specified project")

        # Create Scan record
        scan = Scan(target_id=target_id, tool_name=tool, status="completed")
        db.add(scan)
        db.commit()
        db.refresh(scan)

        # Parse data
        parser = ParserFactory.get_parser(tool)
        parsed_findings = parser.parse(raw_data)

        # Analyze data
        analyzer = AnalyzerService()
        analyzed_findings = analyzer.process_findings(parsed_findings)

        # Apply Guardrails
        guardrail = EthicalGuardrail()

        created_findings = []
        for f in analyzed_findings:
            safe_steps = guardrail.sanitize_checklist(f.get("validation_steps", []))

            db_finding = Finding(
                scan_id=scan.id,
                title=f.get("title", "Unknown"),
                description=f.get("description", ""),
                severity=f.get("severity", "info"),
                type=f.get("type", "unknown"),
                raw_data=f.get("raw_data", {}),
                llm_analysis=f.get("llm_analysis"),
                validation_steps=safe_steps,
                status=f.get("status", "open"),
                bounty_value_estimate=f.get("bounty_value_estimate")
            )
            db.add(db_finding)
            created_findings.append(db_finding)

        db.commit()
        return {"status": "success", "scan_id": scan.id, "findings_count": len(created_findings)}

    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/projects/{project_id}/findings")
def get_project_findings(project_id: int, db: Session = Depends(get_db)):
    # Simple nested join query
    findings = db.query(Finding).join(Scan).join(Target).filter(Target.project_id == project_id).all()
    # Serialize for return manually if avoiding full Pydantic mapping for speed,
    # but let's use a dict comp for simplicity
    return [{"id": f.id, "title": f.title, "severity": f.severity, "status": f.status} for f in findings]

@router.get("/findings/{finding_id}")
def get_finding(finding_id: int, db: Session = Depends(get_db)):
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")
    return {
        "id": finding.id,
        "title": finding.title,
        "description": finding.description,
        "severity": finding.severity,
        "type": finding.type,
        "validation_steps": finding.validation_steps,
        "bounty_value_estimate": finding.bounty_value_estimate,
        "status": finding.status,
        "researcher_feedback": finding.researcher_feedback
    }

@router.post("/findings/{finding_id}/feedback")
def submit_feedback(finding_id: int, feedback: FeedbackRequest, db: Session = Depends(get_db)):
    finding = db.query(Finding).filter(Finding.id == finding_id).first()
    if not finding:
        raise HTTPException(status_code=404, detail="Finding not found")

    # Store feedback to improve future LLM calls (Researcher Feedback Loop)
    feedback_data = {
        "is_false_positive": feedback.is_false_positive,
        "comments": feedback.comments
    }

    finding.researcher_feedback = json.dumps(feedback_data)

    # Optionally update status based on feedback
    if feedback.is_false_positive:
        finding.status = "false_positive"
    else:
        finding.status = "validated"

    db.commit()
    db.refresh(finding)

    return {"status": "success", "finding_status": finding.status, "feedback_recorded": True}

@router.get("/reports/export/{project_id}")
def export_report(project_id: int, format: str = "markdown", db: Session = Depends(get_db)):
    findings = db.query(Finding).join(Scan).join(Target).filter(Target.project_id == project_id).all()
    findings_dicts = [
        {
            "title": f.title,
            "description": f.description,
            "severity": f.severity,
            "type": f.type,
            "validation_steps": f.validation_steps,
            "bounty_value_estimate": f.bounty_value_estimate,
            "status": f.status
        }
        for f in findings
    ]

    reporter = ReporterService()
    if format == "json":
        return Response(content=reporter.to_json(findings_dicts), media_type="application/json")
    elif format == "pdf":
        pdf_bytes = reporter.to_pdf(findings_dicts, title=f"Report for Project {project_id}")
        return Response(content=pdf_bytes, media_type="application/pdf", headers={"Content-Disposition": f"attachment; filename=project_{project_id}_report.pdf"})
    else:
        # Default to markdown
        return {"markdown": reporter.to_markdown(findings_dicts, title=f"Report for Project {project_id}")}
