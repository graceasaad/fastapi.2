from fastapi import HTTPException, status, Response
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from ..models import models, schemas

def to_data(pyd_obj, *, exclude_unset = False):
    if hasattr(pyd_obj,"model_dump"):
        return pyd_obj.model_dump(exclude_unset = exclude_unset)
    return pyd_obj.dict(exclude_unset = exclude_unset)

def create(db: Session, resource: schemas.Resourcecreate):
    try:
        db_obj= models.Resource(**to_data(resource))
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code= status.HTTP_409_CONFLICT, detail= "Resource already exists")

def read_all(db: Session):
    return db.query(models.Resource).all()

def read_one(db: Session,resource_id, id: int):
    obj = db.query(models.Resource).filter(models.Resource.id == resource_id).first()
    if not obj:
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Resource not found")
    return obj

def update(db: Session, resource_id: int, resource: schemas.ResourceUpdate):
    q = db.query(models.Resource).filter(models.Resource.id == resource_id)
    if not q.first():
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Resource not found")
    try:
        q.update(to_data(resource, exclude_unset=True), synchronize_session= False)
        db.commit()
        return q.first()
    except IntegrityError:
            db.rollback()
            raise HTTPException(status_code= status.HTTP_409_CONFLICT, detail= "Resource already exists")

def delete(db:Session, resource_id:int):
    q = db.query(models.Resource).filter(models.Resource.id == resource_id)
    if not q.first():
        raise HTTPException(status_code= status.HTTP_404_NOT_FOUND, detail= "Resource not found")
    q.delete(synchronize_session= False)
    db.commit()
    return Response(status_code= status.HTTP_204_NO_CONTENT)


