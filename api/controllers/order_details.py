from fastapi import HTTPException, status, Response
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from ..models import (models, schemas)

def to_data(pyd_obj, *, exclude_unset = False):
    if hasattr(pyd_obj, "model_dump"):
        return pyd_obj.model_dump(exclude_unset = exclude_unset)
    return pyd_obj.dict(exclude_unset= True) if exclude_unset else pyd_obj.dict()

def create(db: Session, detail: schemas.OrderDetailCreate):
    try:
        db_obj= models.OrderDetail(**to_data(detail))
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Order detail already exists")

def read_all(db: Session):
    return(db.query(models.OrderDetail).options(joinedload(models.OrderDetail.sandwich)).all())

def read_one(db: Session, order_detail_id: int):
    obj = db.query(models.OrderDetail).filter(models.OrderDetail.id == order_detail_id).first()
    if obj is None:
        raise HTTPException(status_code=404, detail="Order detail not found")
    return obj

def update(db: Session, order_detail_id: int, detail: schemas.OrderDetailUpdate):
    q= db.query(models.OrderDetail).filter(models.OrderDetail.id == order_detail_id)
    if not q.first():
        raise HTTPException(status_code=404, detail="Order detail not found")
    try:
        q.update(to_data(detail, exclude_unset= True), synchronize_session=False)
        db.commit()
        return (db.query(models.OrderDetail)
                .options(joinedload(models.OrderDetail.sandwich))
                .get(order_detail_id))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Order detail not found")
def delete(db: Session, order_detail_id: int):
    q= db.query(models.OrderDetail).filter(models.OrderDetail.id == order_detail_id)
    if not q.first():
        raise HTTPException(status_code=404, detail="Order detail not found")
    q.delete(synchronize_session= False)
    db.commit()
    return Response(status_code= status.HTTP_204_NO_CONTENT)












