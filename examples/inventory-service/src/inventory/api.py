from typing import Dict, List

from .models import Item
from .routing import Router
from .store import InMemoryStore

router = Router()
store = InMemoryStore()


def serialize(item: Item) -> Dict[str, object]:
    return {"sku": item.sku, "name": item.name, "quantity": item.quantity}


@router.get("/items")
def list_items() -> List[Dict[str, object]]:
    return [serialize(item) for item in store.list()]


@router.post("/items")
def create_item(sku: str, name: str, quantity: int = 0) -> Dict[str, object]:
    item = Item(sku, name, quantity)
    store.add(item)
    return serialize(item)


@router.post("/items/{sku}/adjust")
def adjust_item(sku: str, delta: int) -> Dict[str, object]:
    return serialize(store.adjust(sku, delta))
