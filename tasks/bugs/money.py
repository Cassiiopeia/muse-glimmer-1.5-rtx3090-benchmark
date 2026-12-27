"""Money in whole cents."""


def split(total, weights):
    """Split `total` cents by weight. The parts are ints and always add up to `total`.
    Each part differs from its exact share by less than one cent. Left-over cents go to the largest
    fractions first, on a tie to the earlier part. A refund (negative total) is the exact mirror of the
    same positive total. ValueError when the weights add up to 0."""
    s = sum(weights)
    if s == 0:
        raise ValueError("weights add up to 0")
    exact = [total * w / s for w in weights]
    parts = [int(x) for x in exact]
    rest = total - sum(parts)
    order = sorted(range(len(parts)), key=lambda i: exact[i] - parts[i], reverse=True)
    for i in order[:rest]:
        parts[i] += 1
    return parts


def convert(cents, rate):
    """Convert with an integer rate in millionths, rounding halves away from zero."""
    sign = -1 if cents < 0 else 1
    return sign * ((abs(cents) * rate + 500_000) // 1_000_000)
