from sqlalchemy import create_engine, text, MetaData, Table, Column, Integer, String, select, insert, update, delete, and_, or_, ForeignKey, UniqueConstraint, func
from sqlalchemy.orm import declarative_base, Mapped, mapped_column, sessionmaker

from redis_metodichka import Session

#PostgreSQL - 'postgresql://user:pass@localhost/mydb'    асинхронная -  'postgresql+asyncpg://user:pass@localhost/mydb'
engine = create_engine("sqlite:///:memory:",echo=True)

#Соединение
with engine.connect() as conn:
    result = conn.execute(text("SELECT * FROM users"))
    for row in result:
        print(row)

#Транзакции
with engine.begin() as conn:  # автоматический commit/rollback
    conn.execute(text("INSERT INTO users (name) VALUES (:name)"), {"name": "Alice"})

with engine.connect() as conn:
    trans = conn.begin()
    try:
        conn.execute(...)
        trans.commit()
    except:
        trans.rollback()
        raise

metadata = MetaData()
users = Table(
    'users', metadata,
    Column('id', Integer, primary_key=True),
    Column('name', String(50), nullable=False),
    Column('fullname', String(100))
)
metadata.create_all(engine)
users.create(engine)

#Удаление
#metadata.drop_all(engine)
#users.drop(engine)


stmt = select(users).where(users.c.id > 1)
result = conn.execute(stmt)

ins = users.insert().values(name='Bob', fullname='Bob Sosovodw')
conn.execute(ins)

upd = users.update().where(users.c.name == 'Bob').values(name='Robert')
conn.execute(upd)

del_stmt = users.delete().where(users.c.name == 'Robert')
conn.execute(del_stmt)

addresses = Table(
    'addresses', metadata,
    Column('id', Integer, primary_key=True),
    Column('user_id', Integer, ForeignKey('users.id')),
    Column('email', String(50)),
    UniqueConstraint('user_id', 'email', name='uq_user_email')
)


Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(Integer,ForeignKey('users.id'), primary_key=True)
    email: Mapped[str] = mapped_column(String, ForeignKey('users.name'))
    name: Mapped[str] = mapped_column(String, ForeignKey('users.name'))


Session = sessionmaker(bind=engine)
session = Session()

#Добавление пользователя
user = User(name='Alice', fullname='Alice Wonderland')
session.add(user)
session.commit()


# Получить все
users = session.query(User).all()

# Фильтр по id
user = session.get(User, 1)  # по первичному ключу

# Фильтрация
users = session.query(User).filter(User.name == 'Alice').all()
user = session.query(User).filter_by(name='Alice').first()

#Обновление
user = session.get(User, 1)
user.name = 'Alicia'
session.commit()

#Удалить
session.delete(user)
session.commit()

# Количество записей
count = session.query(func.count(User.id)).scalar()

# Агрегация
result = session.query(User.name, func.count(Address.id)).join(Address).group_by(User.name).all()

# Пагинация
page = session.query(User).limit(10).offset(20).all()

# Обновление через ORM
stmt = update(User).where(User.name == 'Bob').values(name='Robert')
session.execute(stmt)
session.commit()

