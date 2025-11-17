from fastapi.templating import Jinja2Templates  # ДОБАВЬТЕ ЭТУ СТРОКУ В НАЧАЛО ФАЙЛА
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates  # Добавьте этот импорт
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from app import models, schemas, database
from app.services import product_service
from app.auth import verify_token

router = APIRouter()
security = HTTPBearer()
templates = Jinja2Templates(directory="app/templates")

# Получаем сессию базы данных
def get_db():
    db = database.SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Проверка администратора
async def admin_required(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Проверка, что пользователь является администратором
    """
    token = credentials.credentials
    payload = verify_token(token)
    
    if payload is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )
    
    user_id = payload.get("sub")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    
    if not db_user or not getattr(db_user, 'is_admin', False):  # Безопасная проверка is_admin
        raise HTTPException(
            status_code=403,
            detail="Access denied. Admin privileges required"
        )
    
    return db_user

# HTML админ панель
@router.get("/", response_class=HTMLResponse)
async def admin_panel(
    request: Request,
    current_user: models.User = Depends(admin_required),
    db: Session = Depends(get_db)
):
    """
    HTML админ панель
    """
    products = db.query(models.Product).all()
    users = db.query(models.User).all()
    orders = db.query(models.Order).all()
    
    return templates.TemplateResponse("admin.html", {
        "request": request,
        "products": products,
        "users": users,
        "orders": orders,
        "current_user": current_user
    })

# Добавление товара
@router.post("/products", response_model=schemas.ProductResponse)
def add_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Добавление нового товара (админ)
    """
    return product_service.create_product(product, db)

# Обновление товара
@router.put("/products/{product_id}", response_model=schemas.ProductResponse)
def update_product(
    product_id: int,
    product_update: schemas.ProductUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Обновление товара (админ)
    """
    updated_product = product_service.update_product(product_id, product_update, db)
    if not updated_product:
        raise HTTPException(status_code=404, detail="Product not found")
    return updated_product

# Удаление товара
@router.delete("/products/{product_id}")
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Удаление товара (админ)
    """
    success = product_service.delete_product(product_id, db)
    if not success:
        raise HTTPException(status_code=404, detail="Product not found")
    return {"message": "Product deleted successfully"}

# Просмотр всех заказов
@router.get("/orders", response_model=List[schemas.OrderResponse])
def get_orders(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Получение всех заказов (админ)
    """
    return db.query(models.Order).all()

# Обновление статуса заказа
@router.put("/orders/{order_id}", response_model=schemas.OrderResponse)
def update_order_status(
    order_id: int,
    status: str = Form(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Обновление статуса заказа (админ)
    """
    db_order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if not db_order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    db_order.status = status
    db.commit()
    db.refresh(db_order)
    return db_order

# Просмотр всех пользователей
@router.get("/users", response_model=List[schemas.UserResponse])
def get_users(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Получение всех пользователей (админ)
    """
    return db.query(models.User).all()

# Блокировка пользователя
@router.put("/users/{user_id}/block", response_model=schemas.UserResponse)
def block_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Блокировка пользователя (админ)
    """
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_user.is_active = False
    db.commit()
    db.refresh(db_user)
    return db_user

# Разблокировка пользователя
@router.put("/users/{user_id}/unblock", response_model=schemas.UserResponse)
def unblock_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Разблокировка пользователя (админ)
    """
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db_user.is_active = True
    db.commit()
    db.refresh(db_user)
    return db_user

# Удаление пользователя
@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Удаление пользователя (админ)
    """
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Нельзя удалить самого себя
    if db_user.id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete yourself")
    
    db.delete(db_user)
    db.commit()
    return {"message": "User deleted successfully"}

# Получение статистики
@router.get("/stats")
def get_stats(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(admin_required)
):
    """
    Получение статистики (админ)
    """
    total_users = db.query(models.User).count()
    total_products = db.query(models.Product).count()
    total_orders = db.query(models.Order).count()
    active_orders = db.query(models.Order).filter(models.Order.status == "active").count()
    
    return {
        "total_users": total_users,
        "total_products": total_products,
        "total_orders": total_orders,
        "active_orders": active_orders
    }