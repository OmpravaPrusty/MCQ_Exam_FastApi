from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas, database, utils

router = APIRouter(prefix="/auth", tags=["Auth"])

def assign_class_exams_to_student(db: Session, student: models.User):
    # Get all exams for the student's class
    exams = db.query(models.Exam).filter(models.Exam.class_id == student.class_id).all()
    for exam in exams:
        exists = db.query(models.StudentExam).filter_by(
            student_id=student.id, exam_id=exam.id
        ).first()
        if not exists:
            db.add(models.StudentExam(
                student_id=student.id,
                exam_id=exam.id,
                status="pending"
            ))
    db.commit()

@router.post("/login")
def login_user(login: schemas.LoginSchema, db: Session = Depends(database.get_db)):
    user = db.query(models.User).filter(
        (models.User.username == login.identifier) | (models.User.gmail == login.identifier)
    ).first()
    if not user or not utils.verify_password(login.password, user.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    # Assign all class exams to this student if not already assigned
    assign_class_exams_to_student(db, user)
    # Create JWT with username as "sub"
    access_token = utils.create_jwt({"sub": user.username, "role": user.role})
    return {
        "token": access_token,
        "username": user.username,
        "role": user.role,
        "id": user.id,
        "fullname": user.fullname,
        "gmail": user.gmail
    }
@router.post("/register")
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    # Check if username or gmail already exists
    existing_user = db.query(models.User).filter(
        (models.User.username == user.username) | (models.User.gmail == user.gmail)
    ).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or Gmail already exists")

    # Hash the password before saving
    hashed_password = utils.hash_password(user.password)

    new_user = models.User(
        username=user.username,
        password=hashed_password,  # Store hashed password
        role=user.role,
        class_id=user.class_id,
        fullname=user.fullname,
        gmail=user.gmail
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return {
        "id": new_user.id,
        "username": new_user.username,
        "role": new_user.role,
        "fullname": new_user.fullname,
        "gmail": new_user.gmail
    }