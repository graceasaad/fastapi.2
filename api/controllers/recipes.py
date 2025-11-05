from fastapi import HTTPException, status, Response
from sqlalchemy.orm import Session, joinedload
from sqlalchemy.exc import IntegrityError
from ..models import models, schemas

def to_data(pyd_obj, *, exclude_unset=False):
    if hasattr(pyd_obj, "model_dump"):
        return pyd_obj.model_dump(exlude_unset=exclude_unset)
    return pyd_obj.dict(exclide_unset=exclude_unset)

def create(db:Session, recipe: schemas.RecipeCreate):
    try:
        db_obj= models.Recipe(**to_data(recipe))
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return to_data(db_obj)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Recipe already exists")

def read_all(db: Session):
    return (db.query(models.Recipe)
            .options(joinedload(models.Recipe.sandwich), joinedload(models.Recipe.resource))
            .all())

def read_one(db: Session, recipe_id: int):
    obj = (db.query(models.Recipe)
           .options(joinedload(models.Recipe.sandwich), joinedload(models.Recipe.resource))
           .filter(models.Recipe.id == recipe_id)
           .first())
    if not obj:
        raise HTTPException(status_code=404, detail="Recipe not found")
    return obj

def update(db: Session, recipe_id: int, recipe: schemas.RecipeUpdate):
    q= db.query(models.Recipe).filter(models.Recipe.id == recipe_id)
    if not q.first():
        raise HTTPException(status_code=404, detail="Recipe not found")
    try:
        q.update(to_data(recipe, exclude_unset=True), synchronize_session=False)
        db.commit()
        return (db.query(models.Recipe)
                .options(joinedload(models.Recipe.sandwich),joinedload(models.Recipe.resource))
                .get(recipe_id))
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="Recipe already exists")
def delete(db: Session, recipe_id: int):
    q= db.query(models.Recipe).filter(models.Recipe.id == recipe_id)
    if not q.first():
        raise HTTPException(status_code=404, detail="Recipe not found")
    q.delete(synchronize_session=False)
    db.commit()
    return Response(status_code= status.HTTP_204_NO_CONTENT)









