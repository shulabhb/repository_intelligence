from typing import Dict, List, Optional

from .models import Item


class InMemoryStore:
    """Process-local storage. Contents are lost on restart (see ADR 0001)."""

    def __init__(self) -> None:
        self._items: Dict[str, Item] = {}

    def add(self, item: Item) -> None:
        if item.sku in self._items:
            raise KeyError(f"duplicate sku: {item.sku}")
        self._items[item.sku] = item

    def get(self, sku: str) -> Optional[Item]:
        return self._items.get(sku)

    def adjust(self, sku: str, delta: int) -> Item:
        current = self._items[sku]
        updated = current.with_quantity(current.quantity + delta)
        self._items[sku] = updated
        return updated

    def list(self) -> List[Item]:
        return sorted(self._items.values(), key=lambda item: item.sku)
