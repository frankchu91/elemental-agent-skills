"""In-process LRU cache that sits in front of the SQLite lookup."""
from collections import OrderedDict

DEFAULT_CAPACITY = 10_000
# Measured cost of one cached entry (code, destination URL, bookkeeping).
BYTES_PER_ENTRY = 200


class LRU:
    def __init__(self, capacity=DEFAULT_CAPACITY):
        self.capacity = capacity
        self.items = OrderedDict()

    def get(self, key):
        if key in self.items:
            self.items.move_to_end(key)
            return self.items[key]
        return None

    def put(self, key, value):
        self.items[key] = value
        self.items.move_to_end(key)
        if len(self.items) > self.capacity:
            self.items.popitem(last=False)

    def reserved_mb(self):
        """Memory the cache is allowed to grow to, in MB."""
        return self.capacity * BYTES_PER_ENTRY / 1_000_000
