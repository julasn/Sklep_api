from sqlalchemy.orm import Session
from . import models, schemas


def get_products(db: Session):
    """
    Funkcja do pobierania wszystkich produktów
    """
    return db.query(models.Product).all()


def get_product(db: Session, product_id: int):
    """
    Funckja do pobierania produktu o podanym id
    """
    return db.query(models.Product).filter(models.Product.id == product_id).first()


def create_product(db: Session, product: schemas.ProductCreate):
    """
    Funkcja do tworzenia nowego produktu
    """
    db_product = models.Product(
        name=product.name,
        description=product.description,
        price=product.price,
        quantity=product.quantity
    )
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product


def update_product(db: Session, db_product: models.Product, product: schemas.ProductCreate):
    """
    Funkcja do edycji produktu
    """
    db_product.name = product.name
    db_product.description = product.description
    db_product.price = product.price
    db_product.quantity = product.quantity
    db.commit()
    db.refresh(db_product)
    return db_product


def delete_product(db: Session, db_product: models.Product):
    """
    Funkcja do usuwania produktu
    """
    db.delete(db_product)
    db.commit()
