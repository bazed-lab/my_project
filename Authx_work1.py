from fastapi import *
from pydantic import *
import uvicorn
from authx import *

app = FastAPI()
config = AuthXConfig()
config.JWT_SECRET_KEY="secret"
config.JWT_ACCESS_COOKIE_NAME = "access_token"
config.JWT_TOKEN_LOCATION = ["cookies"]

security = AuthX(config=config)

class UserS(BaseModel):
    username: str
    password: str

@app.post("/login")
def login(cred: UserS, response : Response):
    if cred.username == 'admin' and cred.password=='1':
        token= security.create_access_token(uid= cred.username)
        response.set_cookie(config.JWT_ACCESS_COOKIE_NAME,token)
        return {"access_token": f"{token}"}
    raise HTTPException(status_code=401, detail="Неверное имя пользователя или пароль")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8010)