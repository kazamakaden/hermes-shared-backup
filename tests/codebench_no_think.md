```python
def roman_to_int(s: str) -> int:
    if not isinstance(s, str) or not s:
        raise ValueError("invalid roman numeral")
    vals = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}
    total = 0
    prev = 0
    for ch in s.upper():
        if ch not in vals:
            raise ValueError("invalid roman numeral")
        v = vals[ch]
        if v > prev:
            total += v - 2 * prev
        else:
            total += v
        prev = v
    if int_to_roman(total) != s.upper():
        raise ValueError("invalid roman numeral")
    return total


def int_to_roman(n: int) -> str:
    if not isinstance(n, int) or n <= 0 or n >= 4000:
        raise ValueError("out of range")
    table = [
        (1000, 'M'), (900, 'CM'), (500, 'D'), (400, 'CD'),
        (100, 'C'), (90, 'XC'), (50, 'L'), (40, 'XL'),
        (10, 'X'), (9, 'IX'), (5, 'V'), (4, 'IV'), (1, 'I')
    ]
    out = []
    for v, sym in table:
        while n >= v:
            out.append(sym)
            n -= v
    return ''.join(out)


def merge_intervals(pairs):
    if not pairs:
        return []
    intervals = sorted((a, b) for a, b in pairs)
    merged = [list(intervals[0])]
    for a, b in intervals[1:]:
        if a <= merged[-1][1]:
            if b > merged[-1][1]:
                merged[-1][1] = b
        else:
            merged.append([a, b])
    return [(a, b) for a, b in merged]


def lru_sim(capacity, ops):
    from collections import OrderedDict
    cache = OrderedDict()
    result = []
    for op in ops:
        kind = op[0]
        if kind == 'put':
            _, key, value = op
            if key in cache:
                cache.move_to_end(key)
            cache[key] = value
            if len(cache) > capacity:
                cache.popitem(last=False)
            result.append(None)
        elif kind == 'get':
            _, key = op
            if key in cache:
                cache.move_to_end(key)
                result.append(cache[key])
            else:
                result.append(-1)
        else:
            raise ValueError("unknown op")
    return result
```