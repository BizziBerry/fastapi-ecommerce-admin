from fastapi import FastAPI
from app.database import Base, engine, SessionLocal
from app.models import User, Product
from app.routes import admin, auth, frontend, orders, products
from app.auth import get_password_hash

# Создаём таблицы
Base.metadata.create_all(bind=engine)

# Создаём приложение
app = FastAPI()

# Функция для создания администратора при запуске
@app.on_event("startup")
def create_admin():
    db = SessionLocal()
    try:
        # Проверяем существует ли пользователь admin
        admin_user = db.query(User).filter(User.username == "admin").first()
        if not admin_user:
            # Создаем администратора
            hashed_password = get_password_hash("admin123")
            admin_user = User(
                username="admin",
                email="admin@example.com", 
                password=hashed_password,
                is_admin=True
            )
            db.add(admin_user)
            db.commit()
            print("✅ Администратор 'admin' создан (пароль: admin123)")
        else:
            # Делаем существующего пользователя администратором
            admin_user.is_admin = True
            db.commit()
            print("✅ Пользователь 'admin' назначен администратором")
    except Exception as e:
        print(f"❌ Ошибка при создании администратора: {e}")
    finally:
        db.close()

# Подключаем свои роуты
app.include_router(admin.router, prefix="/admin-panel", tags=["admin-panel"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(frontend.router, tags=["frontend"])
app.include_router(orders.router, prefix="/orders", tags=["orders"])
app.include_router(products.router, prefix="/products", tags=["products"])

# Базовая страница
@app.get("/")
def read_root():
    return {"message": "Добро пожаловать в магазин!"}