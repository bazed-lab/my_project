from fastapi import FastAPI, BackgroundTasks, Query, HTTPException
from pydantic import BaseModel
from datetime import datetime
import os

LOG_FILE = "user_messages.log"

app = FastAPI()

class MessageIn(BaseModel):
    message: str

def log_message(message: str):
    timestamp = datetime.now()
    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write(f"{timestamp} | {message}\n")

@app.post("/log-message/")
async def create_log(payload: MessageIn, background_tasks: BackgroundTasks):
    background_tasks.add_task(log_message, message=payload.message)
    return {"message": f"Лог добавлен: {payload.message}"}

@app.get("/logs/")
async def get_logs(limit: int = Query(100, ge=1, le=1000)):
    if not os.path.exists(LOG_FILE):
        raise HTTPException(status_code=404, detail="Логов нету")
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
        return {"logs": [line.strip() for line in lines[:limit]]}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8081)