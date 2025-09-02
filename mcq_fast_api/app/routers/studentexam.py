from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import models, schemas
from ..database import get_db
from datetime import datetime
from ..utils import get_current_user

router = APIRouter(
    prefix="/studentexam",
    tags=["StudentExam"]
)

# ✅ 1. Get all scheduled exams for the current student
@router.get("/all", response_model=List[schemas.StudentExamOut])
def get_all_student_exams(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    exams = db.query(models.StudentExam).filter(
        models.StudentExam.student_id == current_user.id
    ).all()
    # Remove the 404, just return the list (can be empty)
    return exams

# ✅ 2. Get single student exam (for exam page) for the current student
@router.get("/{student_exam_id}", response_model=schemas.StudentExamOut)
def get_student_exam(
    student_exam_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    student_exam = db.query(models.StudentExam).filter(
        models.StudentExam.id == student_exam_id,
        models.StudentExam.student_id == current_user.id
    ).first()
    if not student_exam:
        raise HTTPException(status_code=404, detail="StudentExam not found")
    return student_exam

# ✅ 3. Update student exam status (start or complete)
from pydantic import BaseModel

class StatusUpdate(BaseModel):
    status: str  # "in_progress" or "completed"

@router.patch("/{student_exam_id}", response_model=schemas.StudentExamOut)
def update_student_exam_status(
    student_exam_id: int,
    data: StatusUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    student_exam = db.query(models.StudentExam).filter(
        models.StudentExam.id == student_exam_id,
        models.StudentExam.student_id == current_user.id
    ).first()
    if not student_exam:
        raise HTTPException(status_code=404, detail="StudentExam not found")

    student_exam.status = data.status
    if data.status == "in_progress":
        student_exam.started_at = datetime.utcnow()
    elif data.status == "completed":
        student_exam.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(student_exam)
    return student_exam

# ✅ 4. Check if the current student can start a specific exam
@router.get("/status/{exam_id}")
def check_exam_status(
    exam_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    student_exam = db.query(models.StudentExam).filter(
        models.StudentExam.exam_id == exam_id,
        models.StudentExam.student_id == current_user.id
    ).first()
    return {
        "can_start": student_exam is None or student_exam.status != "completed"
    }

class AssignExamSchema(schemas.BaseModel):
    student_id: int
    exam_id: int

@router.post("/assign", response_model=schemas.StudentExamOut)
def assign_exam_to_student(
    data: AssignExamSchema,
    db: Session = Depends(get_db)
):
    # Check if already assigned
    existing = db.query(models.StudentExam).filter_by(
        student_id=data.student_id,
        exam_id=data.exam_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Exam already assigned to this student.")

    student_exam = models.StudentExam(
        student_id=data.student_id,
        exam_id=data.exam_id,
        status="pending"
    )
    db.add(student_exam)
    db.commit()
    db.refresh(student_exam)
    return student_exam