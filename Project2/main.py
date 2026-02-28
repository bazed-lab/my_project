from fastapi import FastAPI
from views import router
from schemes import settings
from database import engine, Base

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(router, prefix=settings.api.prefix)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.run.host,
        port=settings.run.port,
        reload=True
    )