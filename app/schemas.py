from pydantic import BaseModel, HttpUrl, field_validator
from typing import List, Optional
from decimal import Decimal

# Схема для создания товара
class ProductCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float
    image_url: Optional[str] = None  # Используем str вместо HttpUrl для гибкости
    category_id: Optional[int] = None
    
    @field_validator('name')
    def name_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Название товара не может быть пустым')
        return v.strip()
    
    @field_validator('price')
    def price_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError('Цена должна быть больше 0')
        return v
    
    @field_validator('image_url')
    def validate_image_url(cls, v):
        if v and not v.startswith(('http://', 'https://')):
            raise ValueError('URL изображения должен начинаться с http:// или https://')
        return v

# Схема для обновления товара
class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    price: Optional[float] = None
    image_url: Optional[str] = None
    category_id: Optional[int] = None
    
    @field_validator('name')
    def name_must_not_be_empty(cls, v):
        if v is not None:
            if not v.strip():
                raise ValueError('Название товара не может быть пустым')
            return v.strip()
        return v
    
    @field_validator('price')
    def price_must_be_positive(cls, v):
        if v is not None and v <= 0:
            raise ValueError('Цена должна быть больше 0')
        return v
    
    @field_validator('image_url')
    def validate_image_url(cls, v):
        if v and not v.startswith(('http://', 'https://')):
            raise ValueError('URL изображения должен начинаться с http:// или https://')
        return v

class ProductResponse(BaseModel):
    id: int
    name: str
    description: Optional[str] = None
    price: float
    image_url: Optional[str] = None
    category_id: Optional[int] = None

    class Config:
        from_attributes = True  # Заменяем orm_mode = True для Pydantic v2

# Схема для категории
class CategoryCreate(BaseModel):
    name: str
    
    @field_validator('name')
    def name_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Название категории не может быть пустым')
        return v.strip()

class CategoryResponse(BaseModel):
    id: int
    name: str

    class Config:
        from_attributes = True

# Схема для пользователя
class UserCreate(BaseModel):
    username: str
    email: str
    password: str
    
    @field_validator('username')
    def username_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError('Имя пользователя не может быть пустым')
        return v.strip()
    
    @field_validator('email')
    def email_must_be_valid(cls, v):
        if '@' not in v:
            raise ValueError('Некорректный email адрес')
        return v.strip()
    
    @field_validator('password')
    def password_must_be_strong(cls, v):
        if len(v) < 6:
            raise ValueError('Пароль должен содержать минимум 6 символов')
        return v

class UserResponse(BaseModel):
    id: int
    username: str
    email: str

    class Config:
        from_attributes = True

# Схема для логина
class UserLogin(BaseModel):
    username: str
    password: str

# Схема для токена
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: Optional[str] = None

# Схема для заказа
class OrderCreate(BaseModel):
    user_id: int
    product_ids: List[int]

class OrderResponse(BaseModel):
    id: int
    user_id: int
    product_ids: List[int]
    total_price: float

    class Config:
        from_attributes = True