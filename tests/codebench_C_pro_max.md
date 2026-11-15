```python
from __future__ import annotations
from collections import OrderedDict

def _int_to_roman(num: int) -> str:
    if num <= 0 or num > 3999:
        raise ValueError
    result = []
    for value, symbol in (
        (1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
        (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
        (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')
    ):
        while num >= value:
            result.append(symbol)
            num -= value
    return ''.join(result)

def roman_to_int(s: str) -> int:
    if not isinstance(s, str) or not s:
        raise ValueError

    up = s.upper()
    values = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}

    total = 0
    n = len(up)

    for i, ch in enumerate(up):
        cur = values.get(ch)
        if cur is None:
            raise ValueError

        nxt = values.get(up[i + 1], 0) if i + 1 < n else 0
        if cur < nxt:
            total -= cur
        else:
            total += cur

    if total <= 0 or total > 3999 or _int_to_roman(total) != up:
        raise ValueError

    return total

def merge_intervals(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not pairs:
        return []

    pairs = sorted(pairs, key=lambda x: x[0])
    merged = []
    cur_start, cur_end = pairs[0]

    for start, end in pairs[1:]:
        if start <= cur_end:
            if end > cur_end:
                cur_end = end
        else:
            merged.append((cur_start, cur_end))
            cur_start, cur_end = start, end

    merged.append((cur_start, cur_end))
    return merged

def lru_sim(capacity: int, ops: list[tuple]) -> list:
    if capacity < 0:
        capacity = 0

    cache = OrderedDict()
    output = []

    for op in ops:
        verb = op[0]

        if verb == 'put':
            key, value = op[1], op[2]
            if capacity > 0:
                if key in cache:
                    cache.move_to_end(key)
                    cache[key] = value
                else:
                    if len(cache) >= capacity:
                        cache.popitem(last=False)
                    cache[key] = value
            output.append(None)

        elif verb == 'get':
            key = op[1]
            if key in cache:
                cache.move_to_end(key)
                output.append(cache[key])
            else:
                output.append(-1)

        else:
            output.append(None)

    return output
```