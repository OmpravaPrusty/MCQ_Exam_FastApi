from fastapi import APIRouter ,Depends,HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..import models,schemas
from datetime import datetime
from typing import List


router = APIRouter(
    prefix="/exams",
    tags=["Exams"]
)
# Get all scheduled exams (admin purpose)
@router.get("/", response_model=List[schemas.ExamOut])
def get_scheduled_exams(db: Session = Depends(get_db)):
    return db.query(models.Exam).all()

# Get all questions for an exam
@router.get("/{exam_id}/questions", response_model=List[schemas.QuestionOut])
def get_exam_questions(exam_id: int, db: Session = Depends(get_db)):
    questions = db.query(models.Question).filter(models.Question.exam_id == exam_id).all()
    if not questions:
        raise HTTPException(status_code=404, detail="No questions found for this exam")
    return questions



#Create Exams
@router.post("/")
async def create_exam(exam_data:schemas.ExamCreate, db: Session =Depends(get_db)):
    try :
        new_exam =models.Exam(
            title=exam_data.title,
            description=exam_data.description,
            class_id=exam_data.class_id,
            start_time=exam_data.start_time,
            end_time=exam_data.end_time,
            duration=exam_data.duration

        )
        db.add(new_exam)
        db.commit()
        db.refresh(new_exam)
        return new_exam
    except Exception as e:
       print(f"Error creating exam '{exam_data.title}': {e}")
       raise HTTPException(status_code=500, detail="Internal Server Error")
    
#Delete exams
@router.delete("/{exam_id}")
async def delete_exam(exam_id: int, db: Session = Depends(get_db)):
    try:
        exam = db.query(models.Exam).filter(models.Exam.id == exam_id).first()
        if not exam:
            raise HTTPException(status_code=404, detail="Exam not found")

        db.delete(exam)
        db.commit()

        return {"message": "Exam deleted successfully"}
    except Exception as e:
        print(f"Error deleting Exam id {exam_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")

#Update Exams
@router.put("/{exam_id}", response_model=schemas.ExamOut)
def update_exam(exam_id: int, exam_data: schemas.ExamCreate, db: Session = Depends(get_db)):
    """Update an existing exam"""
    try:
        # Check if exam exists
        exam = db.query(models.Exam).filter(models.Exam.id == exam_id).first()
        if not exam:
            raise HTTPException(
                status_code=404,
                detail="Exam not found"
            )

        # Update all fields including duration
        exam.title = exam_data.title
        exam.description = exam_data.description
        exam.class_id = exam_data.class_id
        exam.start_time = exam_data.start_time
        exam.end_time = exam_data.end_time
        exam.duration = exam_data.duration  # Added duration field back

        db.commit()
        db.refresh(exam)
        return exam

    except Exception as e:
        db.rollback()
        print(f"Error updating exam id {exam_id}: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )





