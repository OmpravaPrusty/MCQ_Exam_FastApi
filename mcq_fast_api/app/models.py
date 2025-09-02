from sqlalchemy import Column, Integer, String, Text, DateTime, Enum, ForeignKey
from sqlalchemy.orm import relationship
from .database import Base
from datetime import datetime

# Users Table
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(25), nullable=False)
    role = Column(Enum("admin", "student", name="user_roles"), nullable=False)
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=True)
    fullname = Column(String(100), nullable=False)  # <-- Add this line
    gmail = Column(String(100), nullable=False)     # <-- Add this line

    class_rel = relationship("Class", back_populates="students")
    student_exams = relationship("StudentExam", back_populates="student")
    answers = relationship("StudentAnswer", back_populates="student")
    results = relationship("Result", back_populates="student")



# Classes Table
class Class(Base):
    __tablename__ = "classes"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)

    students = relationship("User", back_populates="class_rel")
    exams = relationship("Exam", back_populates="class_rel")


# Exams Table
class Exam(Base):
    __tablename__ = "exams"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100), nullable=False)
    description = Column(Text, nullable=True)
    class_id = Column(Integer, ForeignKey("classes.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    duration = Column(Integer, nullable=False)

    class_rel = relationship("Class", back_populates="exams")
    questions = relationship("Question", back_populates="exam_rel")
    student_exams = relationship("StudentExam", back_populates="exam")


# Questions Table
class Question(Base):
    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    question_text = Column(Text, nullable=False)
    option_a = Column(String(255), nullable=False)
    option_b = Column(String(255), nullable=False)
    option_c = Column(String(255), nullable=False)
    option_d = Column(String(255), nullable=False)
    correct_answer = Column(String(1), nullable=False)

    exam_rel = relationship("Exam", back_populates="questions")
    answers = relationship("StudentAnswer", back_populates="question")


# Student Exams Table (Scheduled exams)
class StudentExam(Base):
    __tablename__ = "student_exams"

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    status = Column(String(50), default="pending")  # pending, in_progress, completed
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    student = relationship("User", back_populates="student_exams")
    exam = relationship("Exam", back_populates="student_exams")


# Student Answers Table
class StudentAnswer(Base):
    __tablename__ = "studentanswer"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    question_id = Column(Integer, ForeignKey("questions.id"), nullable=False)
    selected_answer = Column(String(1), nullable=False)
    


    student = relationship("User", back_populates="answers")
    question = relationship("Question", back_populates="answers")


# Results Table
class Result(Base):
    __tablename__ = "results"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    exam_id = Column(Integer, ForeignKey("exams.id"), nullable=False)
    score = Column(Integer, nullable=False)
    total = Column(Integer, nullable=False)
    student = relationship("User", back_populates="results")
    
