```python
from collections import OrderedDict


def _int_to_roman(n):
    if n <= 0:
        return ""
    table = (
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
    )
    parts = []
    for value, symbol in table:
        while n >= value:
            parts.append(symbol)
            n -= value
    return "".join(parts)


def roman_to_int(s):
    if not isinstance(s, str) or not s:
        raise ValueError

    t = s.upper()
    values = {
        "I": 1,
        "V": 5,
        "X": 10,
        "L": 50,
        "C": 100,
        "D": 500,
        "M": 1000,
    }

    total = 0
    for i, ch in enumerate(t):
        if ch not in values:
            raise ValueError
        if i + 1 < len(t) and values[ch] < values[t[i + 1]]:
            total -= values[ch]
        else:
            total += values[ch]

    if total <= 0 or _int_to_roman(total) != t:
        raise ValueError

    return total


def merge_intervals(pairs):
    if not pairs:
        return []

    intervals = sorted((p[0], p[1]) for p in pairs)
    result = []

    for start, end in intervals:
        if not result or start > result[-1][1]:
            result.append((start, end))
        elif end > result[-1][1]:
            result[-1] = (result[-1][0], end)

    return result


def lru_sim(capacity, ops):
    cache = OrderedDict()
    result = []

    for op in ops:
        command = op[0].lower() if isinstance(op[0], str) else op[0]

        if command in ("put", "p"):
            key = op[1]
            value = op[2]

            if capacity > 0:
                if key in cache:
                    del cache[key]
                cache[key] = value

                if len(cache) > capacity:
                    cache.popitem(last=False)

            result.append(None)

        elif command in ("get", "g"):
            key = op[1]

            if capacity > 0 and key in cache:
                value = cache.pop(key)
                cache[key] = value
                result.append(value)
            else:
                result.append(-1)

        else:
            raise ValueError

    return result
```