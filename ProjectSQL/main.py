from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from views import router

app = FastAPI()
app.include_router(router)

init_db()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8011)