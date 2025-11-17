from sqlalchemy.orm import Session
from app.models import Product
from app.schemas import ProductCreate, ProductUpdate
import logging

logger = logging.getLogger(__name__)

def create_product(product: ProductCreate, db: Session):
    """
    Создание нового товара в базе данных
    """
    try:
        # Создаем словарь с данными товара
        product_data = product.model_dump()
        
        # Валидация URL изображения (дополнительная проверка)
        if product_data.get('image_url'):
            if not product_data['image_url'].startswith(('http://', 'https://')):
                raise ValueError("URL изображения должен начинаться с http:// или https://")
        
        # Создаем объект товара
        db_product = Product(**product_data)
        
        # Добавляем в сессию и сохраняем
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        
        logger.info(f"Создан товар: {db_product.name} (ID: {db_product.id})")
        return db_product
        
    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка при создании товара: {str(e)}")
        raise

def get_product(product_id: int, db: Session):
    """
    Получение товара по ID
    """
    return db.query(Product).filter(Product.id == product_id).first()

def get_all_products(db: Session, skip: int = 0, limit: int = 100):
    """
    Получение списка всех товаров с пагинацией
    """
    return db.query(Product).order_by(Product.id).offset(skip).limit(limit).all()

def update_product(product_id: int, product_update: ProductUpdate, db: Session):
    """
    Обновление товара по ID
    """
    try:
        # Находим товар
        db_product = db.query(Product).filter(Product.id == product_id).first()
        if not db_product:
            return None
        
        # Получаем только переданные данные (исключаем None значения)
        update_data = product_update.model_dump(exclude_unset=True)
        
        # Дополнительная валидация URL изображения при обновлении
        if 'image_url' in update_data and update_data['image_url']:
            if not update_data['image_url'].startswith(('http://', 'https://')):
                raise ValueError("URL изображения должен начинаться с http:// или https://")
        
        # Обновляем поля
        for field, value in update_data.items():
            setattr(db_product, field, value)
        
        # Сохраняем изменения
        db.commit()
        db.refresh(db_product)
        
        logger.info(f"Обновлен товар: {db_product.name} (ID: {db_product.id})")
        return db_product
        
    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка при обновлении товара {product_id}: {str(e)}")
        raise

def delete_product(product_id: int, db: Session):
    """
    Удаление товара по ID
    """
    try:
        # Находим товар
        db_product = db.query(Product).filter(Product.id == product_id).first()
        if not db_product:
            return False
        
        product_name = db_product.name
        
        # Удаляем товар
        db.delete(db_product)
        db.commit()
        
        logger.info(f"Удален товар: {product_name} (ID: {product_id})")
        return True
        
    except Exception as e:
        db.rollback()
        logger.error(f"Ошибка при удалении товара {product_id}: {str(e)}")
        raise

def get_products_by_category(category_id: int, db: Session, skip: int = 0, limit: int = 100):
    """
    Получение товаров по категории
    """
    return db.query(Product).filter(
        Product.category_id == category_id
    ).order_by(Product.id).offset(skip).limit(limit).all()

def search_products(query: str, db: Session, skip: int = 0, limit: int = 100):
    """
    Поиск товаров по названию
    """
    return db.query(Product).filter(
        Product.name.ilike(f"%{query}%")
    ).order_by(Product.id).offset(skip).limit(limit).all()

def get_products_count(db: Session):
    """
    Получение общего количества товаров
    """
    return db.query(Product).count()