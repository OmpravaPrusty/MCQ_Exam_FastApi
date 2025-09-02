from fastapi import FastAPI
from . import models
from .database import engine
from app.routers import auth ,classes ,exams ,questions , results , studentanswers,studentexam
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()



app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # or ["*"] for all origins (not recommended for production)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Create all tables
models.Base.metadata.create_all(bind=engine)

# Register Routers
app.include_router(auth.router)
app.include_router(classes.router)
app.include_router(exams.router)
app.include_router(questions.router)
app.include_router(studentanswers.router)
app.include_router(results.router)
app.include_router(studentexam.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to Student MCQ API"}


