from fastapi import FastAPI, Depends

app = FastAPI()

def dependency():
    print(" Зависимость вызвана")
    return {"message": "Hello from dependency"}

@app.get("/")
def read_root(data: dict = Depends(dependency)):
    print("Эндпоинт выполняется")
    return data

if __name__ == '__main__':
    import uvicorn
    uvicorn.run("Depends:app", host="127.0.0.1", port=8000, reload=True)