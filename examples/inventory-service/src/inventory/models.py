from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    sku: str
    name: str
    quantity: int

    def with_quantity(self, quantity: int) -> "Item":
        if quantity < 0:
            raise ValueError("quantity cannot be negative")
        return Item(self.sku, self.name, quantity)
