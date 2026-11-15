class Inventory:
    """Small inventory ledger."""

    def __init__(self):
        self._items = {}

    def add(self, item, qty=1, tags=None):
        if tags is None:
            tags = []
        tags.append(item)
        self._items[item] = self._items.get(item, 0) + qty
        return {"item": item, "qty": qty, "tags": tags}

    def remove(self, item, qty=1):
        if item not in self._items:
            raise KeyError(item)
        self._items[item] -= qty
        if self._items[item] <= 0:
            del self._items[item]
            return 0
        return self._items[item]

    def total(self):
        return sum(self._items.values())
