```python
from collections import OrderedDict

def _to_roman(n):
    if n <= 0:
        return ""
    vals = [
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
        (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
        (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")
    ]
    out = []
    for v, sym in vals:
        while n >= v:
            out.append(sym)
            n -= v
    return "".join(out)

def roman_to_int(s):
    if not isinstance(s, str) or not s:
        raise ValueError
    t = s.upper()
    m = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    prev = 0
    for ch in reversed(t):
        if ch not in m:
            raise ValueError
        v = m[ch]
        if v < prev:
            total -= v
        else:
            total += v
        prev = v
    if _to_roman(total) != t:
        raise ValueError
    return total

def merge_intervals(pairs):
    if not pairs:
        return []
    arr = sorted(pairs, key=lambda p: (p[0], p[1]))
    res = []
    for s, e in arr:
        if not res or s > res[-1][1]:
            res.append((s, e))
        else:
            if e > res[-1][1]:
                res[-1] = (res[-1][0], e)
    return res

def lru_sim(capacity, ops):
    cache = OrderedDict()
    result = []

    for op in ops:
        if not isinstance(op, (tuple, list)) or not op:
            raise ValueError

        head = op[0]

        if isinstance(head, str):
            name = head.lower()
            if name in ("put", "p", "set", "s"):
                kind = "put"
            elif name in ("get", "g"):
                kind = "get"
            else:
                if len(op) >= 3:
                    kind = "put"
                elif len(op) == 2:
                    kind = "get"
                else:
                    raise ValueError
        else:
            if len(op) >= 3:
                kind = "put"
            elif len(op) == 2:
                kind = "get"
            else:
                raise ValueError

        if kind == "put":
            if len(op) >= 3:
                key, value = op[1], op[2]
            elif (
                len(op) == 2
                and isinstance(op[0], str)
                and op[0].lower() in ("put", "p", "set", "s")
                and isinstance(op[1], (tuple, list))
                and len(op[1]) == 2
            ):
                key, value = op[1]
            else:
                raise ValueError

            if capacity > 0:
                if key in cache:
                    cache[key] = value
                    cache.move_to_end(key)
                else:
                    cache[key] = value
                    if len(cache) > capacity:
                        cache.popitem(last=False)

            result.append(None)
        else:
            if len(op) < 2:
                raise ValueError

            key = op[1]
            if key in cache:
                value = cache[key]
                cache.move_to_end(key)
                result.append(value)
            else:
                result.append(-1)

    return result
```