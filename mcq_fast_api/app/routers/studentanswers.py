
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from .. import models, schemas
from ..database import get_db

router = APIRouter(
    prefix="/exam",
    tags=["ExamAnswers"]
)

@router.post("/{exam_id}/submit")
def submit_exam(
    exam_id: int,
    payload: schemas.ExamSubmit,  # { studentExamId: int, answers: { "1": "A" } }
    db: Session = Depends(get_db)
):
    # 1️⃣ Fetch the student exam record
    student_exam = db.query(models.StudentExam).filter(
        models.StudentExam.id == payload.studentExamId
    ).first()
    if not student_exam:
        raise HTTPException(status_code=404, detail="StudentExam not found")

    if student_exam.status == "completed":
        raise HTTPException(status_code=400, detail="Exam already submitted")

    score = 0
    total_questions = 0

    # 2️⃣ Process each answer (convert key back to int)
    for question_id_str, selected_answer in payload.answers.items():
        try:
            question_id = int(question_id_str)
        except ValueError:
            continue  # skip invalid keys

        question = db.query(models.Question).filter(
            models.Question.id == question_id
        ).first()

        if not question:
            continue

        total_questions += 1

        # ✅ Save student answer
        answer = models.StudentAnswer(
            student_id=student_exam.student_id,
            exam_id=exam_id,
            question_id=question.id,
            selected_answer=selected_answer
        )
        db.add(answer)

        # ✅ Check correctness
        if selected_answer == question.correct_answer:
            score += 1

    # 3️⃣ Mark student exam as completed
    student_exam.status = "completed"
    student_exam.completed_at = datetime.utcnow()

    # 4️⃣ Save result for this exam
    result = models.Result(
        student_id=student_exam.student_id,
        exam_id=exam_id,
        score=score,
        total=total_questions
    )
    db.add(result)

    db.commit()
    db.refresh(student_exam)
    db.refresh(result)

    return {
        "message": "Exam submitted successfully",
        "score": score,
        "total_questions": total_questions
    }
