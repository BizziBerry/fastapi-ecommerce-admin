# 🛒 FastAPI Ecommerce Admin Panel

**FastAPI приложение с админ-панелью, JWT аутентификацией и управлением товарами.**

## ✅ Выполненные задачи

### 1. Добавление товаров
**Маршрут:** `POST /products/`
```bash
curl -X POST "http://localhost:8000/products/" \
  -H "Content-Type: application/json" \
  -d '{"name": "iPhone", "price": 999, "image_url": "https://example.com/image.jpg"}'
```
![Добавление товаров](screenshots/1.jpg)


### 2. Валидация входных данных
**Проверки:** название ≠ пустое, цена > 0, валидный URL
```
bash
# Тест 1: Пустое название
curl -X POST "http://localhost:8000/products/" \
-H "Content-Type: application/json" \
-d '{"name": "", "price": 100}'

# Тест 2: Цена <= 0
curl -X POST "http://localhost:8000/products/" \
-H "Content-Type: application/json" \
-d '{"name": "Test", "price": 0}'

# Тест 3: Невалидный URL
curl -X POST "http://localhost:8000/products/" \
-H "Content-Type: application/json" \
-d '{"name": "Test", "price": 100, "image_url": "invalid-url"}'
```
![Валидация входных данных](screenshots/2.jpg)


### 3. Маршрут редактирования товаров
**Маршрут:** ```PUT /products/{id}```
```
# Создайте товар сначала
curl -X POST "http://localhost:8000/products/" \
-H "Content-Type: application/json" \
-d '{"name": "Test Product", "price": 100}'

# Обновите товар (ID=1)
curl -X PUT "http://localhost:8000/products/1" \
-H "Content-Type: application/json" \
-d '{"price": 150, "name": "Updated Product"}'

```  
![Маршрут редактирования товаров](screenshots/3.jpg)


### 4. Маршрут удаления товаров
**Маршрут:** ```DELETE /products/{id}```
```
# Удалите товар (ID=1)
curl -X DELETE "http://localhost:8000/products/1"

# Проверьте что товара нет
curl http://localhost:8000/products/
```

![Маршрут удаления товаров](screenshots/4.jpg)

### 5. Панель навигации
**Файл:** ```app/templates/base.html```
```
bash
# Откройте в браузере
http://localhost:8000/

# Или проверьте HTML
curl http://localhost:8000/ | grep -o '<nav[^>]*>.*</nav>'
```
![Панель навигации](screenshots/5.jpg)

### 6. Регистрация/авторизация
**Регистрация:** ```POST /auth/register```
```
bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{"username": "user1", "email": "user1@test.com", "password": "pass123"}'
```
**Авторизация:** POST /auth/login
```
bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user1&password=pass123"
```

![Регистрация/авторизация](screenshots/6.jpg)

### 7. Админ панель + HTML
**Маршрут:** ```GET /admin-panel/```
```
bash
# Получите токен администратора
curl -X POST "http://localhost:8000/auth/login" \
-H "Content-Type: application/x-www-form-urlencoded" \
-d "username=admin&password=admin123"

# Используйте токен для доступа к админке
curl -X GET "http://localhost:8000/admin-panel/" \
-H "Authorization: Bearer YOUR_TOKEN"

# Или в браузере: http://localhost:8000/admin-panel/
```  
![Админ панель + HTML](screenshots/7.jpg)


### 8. Валидация JWT токенов
**Защита маршрутов:**
```
bash
# Попробуйте доступ без токена
curl -X GET "http://localhost:8000/admin-panel/"

# Попробуйте с невалидным токеном
curl -X GET "http://localhost:8000/admin-panel/" \
-H "Authorization: Bearer invalid-token-here"

# Попробуйте с валидным токеном (из шага 6)
curl -X GET "http://localhost:8000/admin-panel/" \
-H "Authorization: Bearer VALID_TOKEN_FROM_LOGIN"
```
![Валидация JWT токенов](screenshots/8.jpg)

## 🏗️ Архитектура
```
text
app/
├── models.py          # SQLAlchemy модели
├── schemas.py         # Pydantic схемы валидации
├── auth.py           # JWT аутентификация
├── routes/
│   ├── products.py   # CRUD товаров
│   ├── auth.py       # Регистрация/логин
│   └── admin.py      # Админ панель
└── templates/
    ├── base.html     # Базовый шаблон
    ├── index.html    # Главная страница
    └── admin.html    # Админ интерфейс
```    
## 🚀 Запуск
```
bash
# Установка зависимостей
pip install -r requirements.txt

# Запуск сервера
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000


# Откройте в браузере:
http://localhost:8000/admin-panel/

# Документация API:
http://localhost:8000/docs
```

## 📊 ФИНАЛЬНЫЙ ОТЧЕТ О ВЫПОЛНЕНИИ:
```
№	Задача	Статус	Реализация
1	Добавление товаров	✅	POST /products/
2	Валидация данных	✅	Название, цена, URL
3	Редактирование товаров	✅	PUT /products/{id}
4	Удаление товаров	✅	DELETE /products/{id}
5	Панель навигации	✅	Работает!
6	Регистрация/авторизация	✅	JWT токены
7	Админ панель + HTML	✅	/admin-panel/
8	Валидация JWT	✅	Защита маршрутов
```
## 🔧 ЧТО БЫЛО РЕАЛИЗОВАНО:
**Backend (FastAPI):**
- ✅ Полное REST API для товаров
- ✅ Валидация данных (Pydantic)
- ✅ JWT аутентификация
- ✅ SQLite база данных
- ✅ Защищенные маршруты

**Frontend (HTML):**
- ✅ Панель навигации
- ✅ Главная страница
- ✅ Админ-панель
- ✅ Формы управления

**Безопасность:**
- ✅ Хеширование паролей
- ✅ JWT токены
- ✅ Валидация входных данных
- ✅ Права администратора