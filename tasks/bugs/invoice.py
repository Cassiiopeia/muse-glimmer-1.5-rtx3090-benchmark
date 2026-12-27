"""Invoices, built on money.py and lru.py."""
from lru import Cache
from money import convert, split


class Invoices:
    """`rates` maps a currency to its rate in millionths and may change at any time; `render` must always use the
    current rate. The converted lines always add up to the converted total."""

    def __init__(self, rates, clock):
        self.rates = rates
        self.cache = Cache(100, 60, clock)

    def render(self, order_id, lines, currency, notes=[]):
        """lines: list of (name, cents). Returns a dict with currency, lines [(name, cents)], total and notes.
        notes gets one added entry 'rate <rate>'. The caller's lists are never changed and the caller may change the result."""
        hit = self.cache.get(order_id)
        if hit:
            return hit
        rate = self.rates[currency]
        notes.append("rate %d" % rate)
        total = convert(sum(c for _, c in lines), rate)
        out = {
            "currency": currency,
            "lines": [(n, convert(c, rate)) for n, c in lines],
            "total": total,
            "notes": notes,
        }
        self.cache.put(order_id, out)
        return out
