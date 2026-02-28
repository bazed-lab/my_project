from sqlalchemy import create_engine, String
from sqlalchemy.orm import sessionmaker, declarative_base, Mapped, mapped_column

engine = create_engine('sqlite:///:memory:')
Session = sessionmaker(bind=engine)
session = Session()

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    fullname: Mapped[str] = mapped_column(String)
    email: Mapped[str] = mapped_column(String)

Base.metadata.create_all(engine)

user = User(name='Alice', fullname='Alice Wonderland', email='alice@example.com')
session.add(user)
session.commit()

users = session.query(User).all()
user = session.get(User, 1)
if user:
    print(f'{user.id} | {user.fullname} , {user.email}')