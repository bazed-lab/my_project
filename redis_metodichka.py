import redis
import json
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base


r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

engine = create_engine('sqlite:///:memory:')
Base = declarative_base()
Session = sessionmaker(bind=engine)
session = Session()



class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String)
    email = Column(String)

    def to_dict(self):
        return {"id": self.id, "name": self.name, "email": self.email}


Base.metadata.create_all(engine)
new_user = User(id=1, name="Alex", email="alex@example.com")
session.add(new_user)
session.commit()



def get_user_data(user_id):
    cache_key = f"user:{user_id}"
    cached_data = r.get(cache_key)

    if cached_data != None:
        print(" Данные найдены в кэше (Redis)!")
        return json.loads(cached_data)
    print(" Данных нет в кэше. Делаем запрос в БД...")
    user = session.query(User).filter_by(id=user_id).first()

    if user:
        user_dict = user.to_dict()
        r.set(cache_key, json.dumps(user_dict), ex=60)

        return user_dict

    return None


print(get_user_data(1))

print("-" * 20)

print(get_user_data(1))