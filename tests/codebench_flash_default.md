```python
from collections import OrderedDict

def _int_to_roman(n: int) -> str:
    if n < 1 or n > 3999:
        raise ValueError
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

def roman_to_int(s: str) -> int:
    if not isinstance(s, str) or not s:
        raise ValueError
    t = s.upper()
    values = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    prev = 0
    for ch in reversed(t):
        if ch not in values:
            raise ValueError
        v = values[ch]
        if v < prev:
            total -= v
        else:
            total += v
        prev = v
    if _int_to_roman(total) != t:
        raise ValueError
    return total

def merge_intervals(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not pairs:
        return []
    intervals = sorted(pairs, key=lambda x: (x[0], x[1]))
    merged = [intervals[0]]
    for start, end in intervals[1:]:
        last_start, last_end = merged[-1]
        if start <= last_end:
            if end > last_end:
                merged[-1] = (last_start, end)
        else:
            merged.append((start, end))
    return merged

def lru_sim(capacity: int, ops: list[tuple]) -> list:
    cache = OrderedDict()
    out = []
    for op in ops:
        if op[0] == "get":
            k = op[1]
            if capacity > 0 and k in cache:
                v = cache.pop(k)
                cache[k] = v
                out.append(v)
            else:
                out.append(-1)
        elif op[0] == "put":
            k, v = op[1], op[2]
            if capacity <= 0:
                continue
            if k in cache:
                cache.pop(k)
            elif len(cache) >= capacity:
                cache.popitem(last=False)
            cache[k] = v
    return out
```