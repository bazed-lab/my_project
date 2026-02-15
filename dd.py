# Импортируем всё необходимое для работы.
# typing.List нужен, чтобы указать, что функция возвращает список объектов (для подсказок типа).
from typing import List
# urllib.parse.quote_used - функция, которая преобразует спецсимволы в пароле в безопасный для URL формат.
# Например, символ '@' превращается в '%40', а '!' в '%21'.
from urllib.parse import quote_plus
# FastAPI - фреймворк для создания API. HTTPException - стандартный способ вернуть ошибку с нужным статусом.
from fastapi import FastAPI, HTTPException
# Pydantic.BaseModel - класс, от которого наследуются схемы данных (что приходит в запросе и что уходит в ответе).
from pydantic import BaseModel
# Из SQLAlchemy импортируем типы колонок (String - текст, Integer - целое число).
from sqlalchemy import String, Integer
# ORM - Object Relational Mapping. Позволяет работать с таблицами базы данных как с обычными Python-объектами.
# DeclarativeBase - новый базовый класс для моделей в SQLAlchemy 2.0.
# Mapped - указывает тип поля модели (современный синтаксис).
# mapped_column - задаёт параметры колонки (первичный ключ, уникальность и т.д.).
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
# create_engine - создаёт "движок" базы данных, через который происходят все подключения.
from sqlalchemy import create_engine
# sessionmaker - фабрика сессий. Сессия — это «рабочее место» для общения с базой: через неё делаем запросы.
from sqlalchemy.orm import sessionmaker

# ----------------------------------------------------------------------
# НАСТРОЙКА ПОДКЛЮЧЕНИЯ К БАЗЕ ДАННЫХ PostgreSQL
# ----------------------------------------------------------------------

# Имя пользователя базы данных (обычно 'postgres').
DB_USER = "postgres"
# Пароль от PostgreSQL. Функция quote_plus "упаковывает" пароль так, чтобы спецсимволы не сломали строку подключения.
DB_PASSWORD = quote_plus("111")
# Адрес сервера. Если база на том же компьютере — localhost.
DB_HOST = "localhost"
# Порт, на котором работает PostgreSQL (по умолчанию 5432).
DB_PORT = "5432"
# Имя конкретной базы данных, с которой будем работать. Её нужно заранее создать (CREATE DATABASE fastapi_bd;).
DB_NAME = "fastapi_bd"

# Собираем строку подключения (DSN — Data Source Name).
# Синтаксис: postgresql://имя_пользователя:закодированный_пароль@хост:порт/имя_базы
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Создаём движок SQLAlchemy. Он отвечает за:
# - реальное подключение к базе,
# - преобразование наших Python-запросов в SQL,
# - управление пулом соединений (чтобы не открывать соединение на каждый запрос заново).
# echo=False — не выводить в консоль каждый SQL-запрос (можно включить для отладки).
engine = create_engine(DATABASE_URL, echo=False)

# Создаём фабрику сессий. Сессия — это временное подключение к базе, через которое мы делаем операции.
# bind=engine привязывает сессии к нашему движку.
SessionLocal = sessionmaker(bind=engine)

# ----------------------------------------------------------------------
# ОПИСАНИЕ МОДЕЛИ БАЗЫ ДАННЫХ (таблицы)
# ----------------------------------------------------------------------

# Базовый класс для всех моделей. В нём собрана общая логика SQLAlchemy ORM.
class Base(DeclarativeBase):
    pass

# Описываем таблицу "users".
class User(Base):
    # Явно указываем имя таблицы в базе данных.
    __tablename__ = "users"

    # Колонка id — первичный ключ, целое число. index=True ускоряет поиск по этому полю.
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    # Колонка name — строка, не может быть пустой (nullable=False).
    name: Mapped[str] = mapped_column(String, nullable=False)
    # Колонка email — строка, уникальная (не может повторяться), с индексом для быстрого поиска.
    email: Mapped[str] = mapped_column(String, unique=True, nullable=False, index=True)

# Создаём все таблицы, которые описаны в классе Base (и в наследниках, т.е. User).
# Если таблицы уже есть — ничего не меняет. Выполняется один раз при старте приложения.
Base.metadata.create_all(bind=engine)

# ----------------------------------------------------------------------
# СХЕМЫ PYDANTIC (DTO — Data Transfer Object)
# ----------------------------------------------------------------------

# Схема, которая описывает, какие поля нужно отправить для создания пользователя.
class UserCreate(BaseModel):
    name: str
    email: str

# Схема, которая описывает, какие поля мы отдаём в ответе на запрос.
class UserResponse(BaseModel):
    id: int
    name: str
    email: str

    # model_config — настройки Pydantic V2.
    # "from_attributes": True означает, что Pydantic умеет брать данные прямо из ORM-объектов (из User).
    # Раньше это поле называлось orm_mode.
    model_config = {
        "from_attributes": True
    }

# ----------------------------------------------------------------------
# СОЗДАНИЕ ПРИЛОЖЕНИЯ FASTAPI
# ----------------------------------------------------------------------

# Создаём экземпляр FastAPI — это наше веб-приложение.
app = FastAPI()

# ----------------------------------------------------------------------
# ЭНДПОИНТЫ (точки входа API)
# ----------------------------------------------------------------------

# ----- 1. СОЗДАНИЕ ПОЛЬЗОВАТЕЛЯ (POST /users/) -----
@app.post("/users/", response_model=UserResponse)
def create_user(user: UserCreate):
    """
    Создаёт нового пользователя.
    - Принимает JSON с полями name, email.
    - Возвращает созданную запись с присвоенным id.
    """
    # Открываем новую сессию подключения к базе данных.
    db = SessionLocal()
    try:
        # Проверяем, нет ли уже пользователя с таким email.
        # db.query(User) — готовим запрос к таблице User.
        # .filter(User.email == user.email) — условие: email в базе равен пришедшему email.
        # .first() — берём первую найденную запись (или None, если ничего не нашли).
        existing = db.query(User).filter(User.email == user.email).first()
        # Если запись найдена — выбрасываем HTTP-исключение с кодом 400 (Bad Request).
        if existing:
            raise HTTPException(status_code=400, detail="Email already registered")

        # Создаём объект класса User (пока что просто Python-объект, не в базе).
        new_user = User(name=user.name, email=user.email)
        # Добавляем объект в сессию — он помечается для вставки в базу.
        db.add(new_user)
        # Фиксируем изменения (COMMIT) — теперь запись реально появляется в базе.
        db.commit()
        # Обновляем объект new_user из базы: подтягиваем сгенерированный id и значения по умолчанию.
        db.refresh(new_user)
        # Возвращаем созданного пользователя. Pydantic автоматически превратит ORM-объект в UserResponse.
        return new_user
    finally:
        # ВАЖНО! Закрываем сессию, чтобы освободить соединение с базой.
        db.close()

# ----- 2. ПОЛУЧИТЬ ВСЕХ ПОЛЬЗОВАТЕЛЕЙ (GET /users/) -----
@app.get("/users/", response_model=List[UserResponse])
def get_all_users():
    """
    Возвращает список всех пользователей из таблицы.
    """
    db = SessionLocal()
    try:
        # .all() — получаем все записи из таблицы.
        users = db.query(User).all()
        return users
    finally:
        db.close()

# ----- 3. ПОЛУЧИТЬ ПОЛЬЗОВАТЕЛЯ ПО ID (GET /users/{user_id}) -----
@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int):
    """
    Возвращает одного пользователя по его идентификатору.
    Если пользователь не найден — ошибка 404.
    """
    db = SessionLocal()
    try:
        # Ищем запись с указанным id.
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        return user
    finally:
        db.close()

# ----- 4. УДАЛИТЬ ПОЛЬЗОВАТЕЛЯ ПО ID (DELETE /users/{user_id}) -----
@app.delete("/users/{user_id}")
def delete_user(user_id: int):
    """
    Удаляет пользователя.
    Возвращает JSON с полем "ok": true в случае успеха.
    """
    db = SessionLocal()
    try:
        # Находим пользователя, как в методе get_user.
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        # Удаляем объект из сессии — помечаем на удаление.
        db.delete(user)
        # Подтверждаем удаление в базе.
        db.commit()
        return {"ok": True}
    finally:
        db.close()

# ----------------------------------------------------------------------
# ЗАПУСК ПРИЛОЖЕНИЯ (ЕСЛИ СКРИПТ ВЫПОЛНЯЕТСЯ НАПРЯМУЮ)
# ----------------------------------------------------------------------
if __name__ == "__main__":
    import uvicorn
    # Запускаем сервер Uvicorn.
    # "dd:app" — значит «в файле dd.py возьми объект app».
    # reload=True — автоматически перезагружать сервер при изменениях в коде.
    uvicorn.run("dd:app", host="127.0.0.1", port=8010, reload=True)