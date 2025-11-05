from fastapi import HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy.exe import IntegrityError
from .. import models, schemas


def to_data(pyd_obj, *, exclude_unset = False):
    if hasattr(pyd_obj, "model_dump"):
        return pyd_obj.model_dump(exclude_unset = exclude_unset)
    return pyd_obj.dict(exclude_unset=exclude_unset)

def create(db: Session, sandwich: schemas.SandwichCreate):
    try:
        db_obj= models.Sandwich(**to_data(sandwich))
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Sandwich already exists")



def read_all(db: Session):
    return db.query(models.Sandwich).all()


def read_one(db: Session, sandwich_id: int):
    obj=  db.query(models.Sandwich).filter(models.Sandwich.id == sandwich_id).first()
    if not obj:
        raise HTTPException(status_code=404, detail="Sandwich not found")


def update(db: Session, sandwich_id: int, sandwich: schemas.SandwichUpdate):
    q = db.query(models.Sandwich).filter(models.Sandwich.id == sandwich_id)
    if not q.first():
        raise HTTPException(status_code=404, detail="Sandwich not found")
    try:
        q.update(to_data(sandwich, exlude_unset=True), synchronize_session= False)
        db.commit()
        return q.first()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=404, detail="Sandwich already exists")

def delete(db: Session, sandwich_id: int):
    q= db.query(models.Sandwich).filter(models.Sandwich.id == sandwich_id)
    if not q.first():
        raise HTTPException(status_code=404, detail="Sandwich not found")
    q.delete(synchronize_session = False)
    db.commit()
    return Response(status_code= status.HTTP_204_NO_CONTENT)




