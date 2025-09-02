# app/routers/classes.py
from fastapi import APIRouter,Depends,HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from ..import models,schemas

router = APIRouter(
    prefix="/questions",
    tags=["Questions"]
)

@router.get("/", response_model=list[schemas.QuestionOut])
async def get_question(db: Session = Depends(get_db)):
    return db.query(models.Question).all()

#Create Questions
@router.post("/", response_model=schemas.QuestionOut)
async def create_Question(question_data : schemas.QuestionCreate,db:Session = Depends(get_db)):
    try:
        new_question = models.Question(
            exam_id = question_data.exam_id,
            question_text = question_data.question_text,
            option_a = question_data.option_a,
            option_b = question_data.option_b,
            option_c = question_data.option_c,
            option_d = question_data.option_d,
            correct_answer =question_data.correct_answer
        )
        db.add(new_question)
        db.commit()
        db.refresh(new_question)
        return new_question
    except Exception as e:
        print(f"Error creating question '{question_data.question_text}': {e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
    

#UPDATE Questions
@router.put("/{question_id}",response_model=schemas.QuestionOut)
async def update_question(question_id:int, question_data:schemas.QuestionCreate, db:Session= Depends(get_db)):
    try:
        question = db.query(models.Question).filter(models.Question.id == question_id).first()
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        question.exam_id = question_data.exam_id
        question.question_text = question_data.question_text
        question.option_a = question_data.option_a
        question.option_b = question_data.option_b
        question.option_c = question_data.option_c
        question.option_d = question_data.option_d
        question.correct_answer = question_data.correct_answer
        db.commit()
        db.refresh(question)
        return question
    except Exception as e:
        print(f"Error updating question id {question_id}:{e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")
    

#DELETE QUESTIONS

@router.delete("/{question_id}", response_model=schemas.QuestionOut)
async def delete_question(question_id:int ,db:Session = Depends(get_db)):
    try:
        question= db.query(models.Question).filter(models.Question.id == question_id).first()
        if not question:
            raise HTTPException(status_code=404, detail="Question not found")
        db.delete(question)
        db.commit()
        return{"message":"Questions Deleted Succesfully"}
    except Exception as e:
        print(f"Error in deleting question id :{question_id}:{e}")
        raise HTTPException(status_code=500, detail="Internal Server Error")



    

        
        

    
