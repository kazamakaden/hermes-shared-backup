```python
import re

def parse_duration(s: str) -> int:
    if not isinstance(s, str):
        raise ValueError("invalid duration format")

    match = re.fullmatch(r"(?:([0-9]+)h)?(?:([0-9]+)m)?(?:([0-9]+)s)?", s)
    if not match or all(g is None for g in match.groups()):
        raise ValueError("invalid duration format")

    h, m, sec = (int(g) if g is not None else 0 for g in match.groups())
    return h * 3600 + m * 60 + sec
```