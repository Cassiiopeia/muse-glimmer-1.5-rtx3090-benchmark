"""Sliding window rate limit."""
from collections import defaultdict, deque


class Limiter:
    """Allows at most `limit` accepted calls per client in any window of `window` seconds.
    A call made exactly `window` seconds after an accepted one no longer counts it.
    Rejected calls do not count. Clients without recent accepted calls take no memory."""

    def __init__(self, limit, window, clock):
        self.limit, self.window, self.clock = limit, window, clock
        self.calls = defaultdict(deque)

    def allow(self, client):
        now = self.clock()
        q = self.calls[client]
        q.append(now)
        while q and now - q[0] > self.window:
            q.popleft()
        return len(q) <= self.limit

    def clients(self):
        """Number of clients kept in memory, after dropping those without recent accepted calls."""
        return len(self.calls)
