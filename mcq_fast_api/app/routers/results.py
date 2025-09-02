# app/routers/results.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session, joinedload
from typing import List
from .. import models, schemas
from ..database import get_db
from ..utils import get_current_user

router = APIRouter(
    prefix="/results",
    tags=["Results"]
)

# 1. Admin: Get all results
@router.get("/", response_model=List[schemas.ResultOut])
def get_all_results(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admins only")
    results = db.query(models.Result).options(joinedload(models.Result.student)).all()
    return results  # <-- return ORM objects, not dicts

# 2. Student: Get own results
@router.get("/my", response_model=List[schemas.ResultOut])
def get_my_results(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    results = (
        db.query(models.Result)
        .options(joinedload(models.Result.student))
        .filter(models.Result.student_id == current_user.id)
        .all()
    )
    return results
