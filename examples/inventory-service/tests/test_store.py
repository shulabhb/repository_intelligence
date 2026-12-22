import unittest

from inventory.models import Item
from inventory.store import InMemoryStore


class StoreTests(unittest.TestCase):
    def test_add_and_get(self) -> None:
        store = InMemoryStore()
        store.add(Item("a", "Apple", 1))
        self.assertEqual(store.get("a"), Item("a", "Apple", 1))

    def test_duplicate_sku_rejected(self) -> None:
        store = InMemoryStore()
        store.add(Item("a", "Apple", 1))
        with self.assertRaises(KeyError):
            store.add(Item("a", "Apple", 2))

    def test_negative_quantity_rejected(self) -> None:
        store = InMemoryStore()
        store.add(Item("a", "Apple", 1))
        with self.assertRaises(ValueError):
            store.adjust("a", -2)


if __name__ == "__main__":
    unittest.main()
