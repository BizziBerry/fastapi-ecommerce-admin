from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from typing import List
from app import models, schemas, database
from app.services import product_service

router = APIRouter()

# Получаем сессию базы данных как зависимость
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Создание товара
@router.post("/", response_model=schemas.ProductResponse)
def create_product(product: schemas.ProductCreate, db: Session = Depends(get_db)):
    """
    Создание нового товара
    """
    # Валидация автоматически выполняется через схему ProductCreate
    db_product = product_service.create_product(product, db)
    return db_product

# Получение всех товаров
@router.get("/", response_model=List[schemas.ProductResponse])
def read_products(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Получение списка товаров с пагинацией
    """
    db_products = product_service.get_all_products(db, skip=skip, limit=limit)
    return db_products

# Получение товара по ID
@router.get("/{product_id}", response_model=schemas.ProductResponse)
def read_product(product_id: int, db: Session = Depends(get_db)):
    """
    Получение товара по ID
    """
    db_product = product_service.get_product(product_id, db)
    if db_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return db_product

# Обновление товара
@router.put("/{product_id}", response_model=schemas.ProductResponse)
def update_product(
    product_id: int, 
    product_update: schemas.ProductUpdate, 
    db: Session = Depends(get_db)
):
    """
    Обновление товара по ID (частичное обновление)
    """
    updated_product = product_service.update_product(product_id, product_update, db)
    if updated_product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated_product

# Удаление товара
@router.delete("/{product_id}")
def delete_product(product_id: int, db: Session = Depends(get_db)):
    """
    Удаление товара по ID
    """
    success = product_service.delete_product(product_id, db)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

# Получение товаров по категории
@router.get("/category/{category_id}", response_model=List[schemas.ProductResponse])
def read_products_by_category(
    category_id: int, 
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """
    Получение товаров по категории
    """
    db_products = product_service.get_products_by_category(
        category_id, db, skip=skip, limit=limit
    )
    return db_products