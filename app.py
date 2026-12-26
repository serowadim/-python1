import json
import os

from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StrictInt

from warehouse import BusinessError, Warehouse


class Reservation(BaseModel):
    id: str
    sku: str
    quantity: StrictInt


def create_app():
    path = os.getenv("APP_CONFIG", "examples/config.json")
    with open(path, encoding="utf-8-sig") as f:
        stock = json.load(f)["stock"]

    warehouse = Warehouse(stock)
    api = FastAPI()

    @api.exception_handler(BusinessError)
    async def handle_error(request, exc):
        return JSONResponse({"detail": exc.code}, status_code=exc.status)

    @api.post("/reservations", status_code=201)
    async def reserve(data: Reservation):
        warehouse.reserve(data.id, data.sku, data.quantity)
        return {"id": data.id}

    @api.delete("/reservations/{rid}", status_code=204)
    async def cancel(rid: str):
        warehouse.cancel(rid)

    @api.get("/state")
    async def state():
        return warehouse.state()

    return api


app = create_app()
