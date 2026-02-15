from sqlalchemy import *
from pydantic_settings import *
from sqlalchemy.orm import *
from pydantic import BaseModel
from sqlalchemy.orm import sessionmaker, DeclarativeBase
import datetime
from typing import Annotated

#Пояснение на 106 - 113
intpk = Annotated[int, mapped_column(primary_key=True)]
created_at = Annotated[datetime.datetime, mapped_column(server_default=text("TIMEZONE('utc', now())"))]
update_at = Annotated[datetime.datetime, mapped_column(
        server_default=text("TIMEZONE('utc', now())"),
        onupdate=datetime.datetime.now,
    )]
str_100 = Annotated[str, 100]

# подключение к PostgreSQL через DSN
# engine = create_engine('postgresql://user:password@localhost/mydatabase')

# В проекте должно быть несколько файлов по типу config.py который будет подключаться к БД с помощью pydantic
class Setting(BaseModel):
    DB_HOST: str
    DB_PORT: int
    DB_USER: str
    DB_PASS: str
    DB_NAME: str

    @property
    def db_URL_asyncpg(self):
        return f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    @property
    def db_URL_psycopg(self):
        return f"postgresql+psycopg://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

    model_config = SettingsConfigDict(env_file=".env")


settings = Setting()


# Теперь рассмотрим как это всё настроить к примеру мы теперь в другом файле database.py и мы импортировали всё что нам нужно
engine = create_engine(
    url=settings.db_URL_psycopg,
    pool_size=5,  # настраиваем максимальное количество подключений
    max_overflow=10 #доп подключения
)

#первый запрос с помощью контекстного менеджера и Qwery Builder
metadata = MetaData()

worker_table = Table(
    "worker",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("username", String),
)

#Эту функцию с построением и все остальные в которых мы будем что то строить желательно выносить в отдельный файл к примеру core.py
def create_tables():
    metadata.drop_all(engine)
    metadata.create_all(engine)

def insert_data():
    with engine.connect() as conn:
        stmt = insert(worker_table).values(
            [
                {"username": "admin", "password": "admin123"},
                {"username": "user", "password": "123"},
            ]
        )
        conn.execute(stmt)
        conn.commit()


#sessionmaker()
sess = sessionmaker(bind=engine)



class Base(DeclarativeBase):
    type_annotation_map = {
        str_100 : String(100)
    }

#Декларотивный стиль
class Worker(Base):
    __tablename__ = "worker"
    id : Mapped[int] = mapped_column(primary_key=True)
    username : Mapped[str]


def inserts_data():
    with sess() as session:
        worker_bobr = Worker(username="Bobr")
        worker_volk = Worker(username="Volk")
        session.add_all([worker_bobr, worker_volk])
        session.commit()

class ResumeOrm(Base):
    __tablename__ = "resumes"
    id : Mapped[intpk] # а могло быть снова { id : Mapped[intpk] = mapped_column(primary_key=True) } используем динамическое программирование
    bio : Mapped[str_100] #Ограничиваем сколько можно символов вписать. Второй вариант - mapped_column(String(100))
    compensation: Mapped[int | None]
    worker_id = Mapped[int] = mapped_column(ForeignKey("worker.id"), ondelete="CASCADE")
    created_at: Mapped[created_at] # а могло быть снова { mapped_column(server_default=text("TIMEZONE('utc', now())")) } используем динамическое программирование
    update_at: Mapped[update_at]

#Создаём новый тип данных
#intpk = Annotated[int, mapped_column(primary_key=True)]
#Тоже самое делаем и с created_at и update_at
# created_at = Annotated[datetime.datetime, mapped_column(server_default=text("TIMEZONE('utc', now())"))]
# update_at = Annotated[datetime.datetime, mapped_column(
#         server_default=text("TIMEZONE('utc', now())"),
#         onupdate=datetime.datetime.now,
#     )]