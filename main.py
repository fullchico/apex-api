import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

load_dotenv()

APP_HOST = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT = int(os.getenv("APP_PORT", "8000"))
APP_DEBUG = os.getenv("APP_DEBUG", "false").lower() == "true"
APP_TITLE = os.getenv("APP_TITLE", "API")

app = FastAPI(title=APP_TITLE)


# Modelo de dados
class Item(BaseModel):
    id: int | None = None
    name: str
    description: str | None = None
    price: float


# Banco de dados em memória (exemplo)
items_db: dict[int, Item] = {}
item_counter = 0


# Controller de exemplo - CRUD de Items
@app.get("/")
def read_root():
    return {"message": "Bem-vindo à API!"}


@app.get("/items")
def list_items():
    return list(items_db.values())


@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    return items_db[item_id]


@app.post("/items", status_code=201)
def create_item(item: Item):
    global item_counter
    item_counter += 1
    item.id = item_counter
    items_db[item_counter] = item
    return item


@app.put("/items/{item_id}")
def update_item(item_id: int, item: Item):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    item.id = item_id
    items_db[item_id] = item
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int):
    if item_id not in items_db:
        raise HTTPException(status_code=404, detail="Item não encontrado")
    del items_db[item_id]
    return None


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=APP_HOST, port=APP_PORT, reload=APP_DEBUG)
