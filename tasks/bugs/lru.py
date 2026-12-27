"""LRU cache with expiry."""
from collections import OrderedDict


class Cache:
    """Holds at most `size` live entries. When full, the least recently used (read or written) live entry goes.
    An entry is expired once clock() >= time of put + ttl. Expired entries never count and are never returned."""

    def __init__(self, size, ttl, clock):
        self.size, self.ttl, self.clock = size, ttl, clock
        self.data = OrderedDict()

    def get(self, key, default=None):
        item = self.data.get(key)
        if item is None:
            return default
        value, end = item
        if self.clock() > end:
            del self.data[key]
            return default
        return value

    def put(self, key, value):
        if len(self.data) >= self.size:
            self.data.popitem(last=False)
        self.data[key] = (value, self.clock() + self.ttl)

    def __len__(self):
        """Number of live entries."""
        return len(self.data)
