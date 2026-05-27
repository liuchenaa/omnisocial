from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas import ReportCreate, ReportOut
from auth import get_db, get_current_user
from models import Report, User, Post

router = APIRouter(tags=["reports"])

@router.post("/", response_model=ReportOut)
def create_report(report: ReportCreate, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    r = Report(
        reporter_id=current_user.id,
        target_type=report.target_type,
        target_id=report.target_id,
        reason=report.reason
    )
    db.add(r)
    db.commit()
    db.refresh(r)
    return r

@router.get("/", response_model=list[ReportOut])
def list_reports(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    # 管理员可查看所有举报
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权访问")
    return db.query(Report).order_by(Report.created_at.desc()).all()

@router.put("/{report_id}/resolve")
def resolve_report(report_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="无权操作")
    r = db.query(Report).filter(Report.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="举报不存在")
    r.status = "resolved"
    db.commit()
    return {"detail": "已处理"}
