"""Synthetic inventory service used as a repository-intelligence example."""

from .models import Item
from .store import InMemoryStore

__all__ = ["Item", "InMemoryStore"]
