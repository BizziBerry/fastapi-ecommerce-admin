from fastapi import APIRouter, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from app import models, schemas, database
from app.auth import (
    get_password_hash, 
    verify_password, 
    create_access_token,
    create_refresh_token
)

router = APIRouter()

# Регистрация пользователя
@router.post("/register", response_model=schemas.UserResponse)
def register_user(user: schemas.UserCreate, db: Session = Depends(database.get_db)):
    """
    Регистрация нового пользователя
    """
    # Проверка, существует ли уже пользователь с таким именем
    db_user = db.query(models.User).filter(models.User.username == user.username).first()
    if db_user:
        raise HTTPException(
            status_code=400, 
            detail="Username already registered"
        )
    
    # Проверка, существует ли уже пользователь с таким email
    db_email = db.query(models.User).filter(models.User.email == user.email).first()
    if db_email:
        raise HTTPException(
            status_code=400, 
            detail="Email already registered"
        )

    # Хэшируем пароль перед сохранением
    hashed_password = get_password_hash(user.password)
    
    # Создаем пользователя
    db_user = models.User(
        username=user.username, 
        email=user.email, 
        password=hashed_password
    )
    
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    
    return db_user

# Авторизация пользователя
@router.post("/login")
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(), 
    db: Session = Depends(database.get_db)
):
    """
    Авторизация пользователя и выдача JWT токена
    """
    # Ищем пользователя по username
    db_user = db.query(models.User).filter(models.User.username == form_data.username).first()
    
    if db_user is None or not verify_password(form_data.password, db_user.password):
        raise HTTPException(
            status_code=401, 
            detail="Invalid credentials"
        )

    # Генерация JWT токенов
    access_token = create_access_token(data={"sub": str(db_user.id)})
    refresh_token = create_refresh_token(data={"sub": str(db_user.id)})
    
    return {
        "access_token": access_token, 
        "refresh_token": refresh_token,
        "token_type": "bearer"
    }

# Обновление токена
@router.post("/refresh")
def refresh_token(refresh_token: str, db: Session = Depends(database.get_db)):
    """
    Обновление access токена с помощью refresh токена
    """
    from app.auth import verify_refresh_token
    
    payload = verify_refresh_token(refresh_token)
    if payload is None:
        raise HTTPException(
            status_code=401, 
            detail="Invalid refresh token"
        )
    
    user_id = payload.get("sub")
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    
    if db_user is None:
        raise HTTPException(
            status_code=401, 
            detail="User not found"
        )
    
    # Генерация нового access токена
    new_access_token = create_access_token(data={"sub": str(db_user.id)})
    
    return {
        "access_token": new_access_token,
        "token_type": "bearer"
    }