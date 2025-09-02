from pydantic import BaseModel, ConfigDict, EmailStr
from datetime import datetime
from typing import List, Optional,Dict

# ----------------------------
# User Schemas
# ----------------------------
class UserBase(BaseModel):
    username: str
    password: str
    role: str
    class_id: Optional[int] = None

class UserCreate(BaseModel):
    username: str
    password: str
    role: str
    class_id: int
    fullname: str
    gmail: EmailStr

class UserOut(BaseModel):
    id: int
    username: str
    role: str
    class_id: int
    fullname: str
    gmail: EmailStr

    class Config:
        from_attributes = True

class LoginSchema(BaseModel):
    identifier: str
    password: str

class ExamOut(BaseModel):
    id: int
    title: str
    description: str | None
    duration: int
    start_time: datetime
    end_time: datetime
class StatusUpdate(BaseModel):
    status: str
class ExamSubmit(BaseModel):
    studentExamId: int
    answers: Dict[str, str]

# ----------------------------
# Class Schemas
# ----------------------------
class ClassBase(BaseModel):
    name: str

class ClassCreate(ClassBase):
    pass

class ClassOut(ClassBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------------------
# Exam Schemas
# ----------------------------
class ExamBase(BaseModel):
    title: str
    description: str
    class_id: int
    start_time: datetime
    end_time: datetime
    duration: int

class ExamCreate(ExamBase):
    pass

class ExamOut(ExamBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------------------
# Question Schemas
# ----------------------------
class QuestionBase(BaseModel):
    exam_id: int
    question_text: str
    option_a: str
    option_b: str
    option_c: str
    option_d: str
    correct_answer: str

class QuestionCreate(QuestionBase):
    pass

class QuestionOut(QuestionBase):
    id: int
    model_config = ConfigDict(from_attributes=True)

# ----------------------------
# Student Exam / Submission Schemas
# ----------------------------
class StudentExamOut(BaseModel):
    id: int
    student_id: int
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    exam: ExamOut  

    model_config = ConfigDict(from_attributes=True)

class StudentAnswerBase(BaseModel):
    question_id: int
    selected_answer: str
class BulkAnswer(BaseModel):
    student_id: int
    exam_id: int
    answers: List[StudentAnswerBase]

class StudentAnswerCreate(StudentAnswerBase):
    student_id: int
    exam_id: int

class StudentAnswerOut(BaseModel):
    id: int
    student_id: int
    exam_id: int
    question_id: int
    selected_answer: str

    class Config:
        orm_mode = True

# ----------------------------
# Result Schema
# ----------------------------
# Add this to schemas.py
class ResultStudent(BaseModel):
    id: int
    username: str
    fullname: str
    gmail: str

    class Config:
        from_attributes = True

class ResultOut(BaseModel):
    id: int
    exam_id: int
    student_id: int
    score: float
    total: int
    student: ResultStudent  # <-- nested student

    class Config:
        from_attributes = True


# ----------------------------
# Exam Submission Request
# ----------------------------


# ----------------------------
# Auth Token Schema
# ----------------------------
class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
from pydantic import BaseModel

class UserRegister(BaseModel):
    username: str
    password: str
    fullname: str
    gmail: str
    role: str
    class_id: int | None = None
