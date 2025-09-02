# app/routers/classes.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas

router = APIRouter(
    prefix="/classes",
    tags=["Classes"]
)

# ✅ Get all classes
@router.get("/", response_model=list[schemas.ClassOut])
async def get_classes(db: Session = Depends(get_db)):
    return db.query(models.Class).all()

# ✅ Create class
@router.post("/", response_model=schemas.ClassOut)
async def create_class(class_data: schemas.ClassCreate, db: Session = Depends(get_db)):
    new_class = models.Class(name=class_data.name)
    db.add(new_class)
    db.commit()
    db.refresh(new_class)
    return new_class

# ✅ Update class
@router.put("/{class_id}", response_model=schemas.ClassOut)
async def update_class(class_id: int, class_data: schemas.ClassCreate, db: Session = Depends(get_db)):
    class_obj = db.query(models.Class).filter(models.Class.id == class_id).first()
    if not class_obj:
        raise HTTPException(status_code=404, detail="Class not found")
    class_obj.name = class_data.name
    db.commit()
    db.refresh(class_obj)
    return class_obj

# ✅ Delete class
@router.delete("/{class_id}")
async def delete_class(class_id: int, db: Session = Depends(get_db)):
    class_obj = db.query(models.Class).filter(models.Class.id == class_id).first()
    if not class_obj:
        raise HTTPException(status_code=404, detail="Class not found")
    db.delete(class_obj)
    db.commit()
    return {"detail": "Class deleted successfully"}
