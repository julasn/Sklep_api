from app.websocket import router as websocket_router
from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from app import crud, models, schemas
from app.database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sklep API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(websocket_router)

def get_db():
    """
    Funkcja do połączenia z bazą danych
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/products", response_model=list[schemas.Product])
def read_products(db: Session = Depends(get_db)):
    """
    Funkcja pobiera listę wszystkich produktów dostępnych w sklepie.
   """
    return crud.get_products(db)

@app.post("/products", response_model=schemas.Product)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """Funkcja dodaje nowy produkt"""
    return crud.create_product(db, product)

@app.put("/products/{product_id}", response_model=schemas.Product)
def update_product(product_id: int, product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """Funkcja aktualizuje produkt"""
    db_product = crud.get_product(db, product_id)
    if not db_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return crud.update_product(db, db_product, product)


@app.delete("/products/{product_id}", response_model=schemas.Product)
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """ Funkcja do usuwania produktu """
    product = crud.get_product(db, product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    if product.quantity > 1:
        product.quantity -= 1
        db.commit()
        db.refresh(product)
    else:
        crud.delete_product(db, product)
        product.quantity = 0
        product.name += " (deleted)"
        product.price = 0.0
        product.description = ""

    return product
