from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

app = FastAPI()

class ItemNotFoundError(Exception):
    def __init__(self, item_id: int):
        self.item_id = item_id

@app.exception_handler(ItemNotFoundError)
async def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    return JSONResponse(
        status_code=404,
        content={
            "error": "ItemNotFound",
            "message": f"Item with id {exc.item_id} was not found"
        }
    )

@app.get("/items/{item_id}")
async def read_item(item_id: int):
    existing_ids = [1, 2, 3]
    if item_id not in existing_ids:
        raise ItemNotFoundError(item_id)
    return {"item_id": item_id, "name": f"Item {item_id}"}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run("ErrorsCustom:app", host="127.0.0.1", port=8000, reload=True)