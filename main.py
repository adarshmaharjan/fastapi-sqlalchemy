from fastapi import FastAPI, Depends, HTTPException

from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models import Base, Item

from crud import get_item, create_item
from schemas import ItemCreate, Item

app = FastAPI()

Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/items/", response_model=Item)
async def create_item_endpoint(item: ItemCreate, db:Session = Depends(get_db)):
    return create_item(db, item=item)

@app.get("/items/{item_id}", response_model=Item)
async def get_item_endpoint(item_id: int, db: Session = Depends(get_db)):
    item = get_item(db, item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item

@app.put("/items/{item_id}")
async def update_item_endpoint(item_id: int, name: str, description: str, db:Session= Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")

    item.name = name
    item.description = description
    db.commit()
    db.refresh(item)
    return item

@app.delete("/items/{item_id}")
async def delete_item_endpoint(item_id: int, db: Session = Depends(get_db)):
    item = db.query(Item).filter(Item.id == item_id).first()

    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    db.delete(item)
    db.commit()

    return {"message": "Item deleted successfully"}