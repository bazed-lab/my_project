#----------------------------------------
#Точка входа, создание приложения
#----------------------------------------

from fastapi import FastAPI
from views import router

app = FastAPI(title="Пользовательское API")
app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8010)

    #Если привышен лимит то все эндпоинты блокируются
