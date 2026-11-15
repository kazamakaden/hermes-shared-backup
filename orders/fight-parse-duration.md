TASK: parse_duration

Answer with ONE fenced ```python block and nothing else outside the fence. No test code, no prose.

Implement exactly this function:

def parse_duration(s: str) -> int:
    ...

Rules:
1. Input is a string of one or more components, each = positive integer followed by one unit letter from d, h, m, s.
2. Examples that must work: "90m" -> 5400, "1h30m" -> 5400, "45s" -> 45, "3h" -> 10800, "2d5h10m30s" -> 189030, "0s" -> 0.
3. Leading/trailing whitespace in the whole string is allowed and stripped (" 2h " -> 7200).
4. Components must appear in descending unit order (d, h, m, s). "30m1h" must raise ValueError.
5. A unit must not repeat. "1h30h" must raise ValueError.
6. Empty string, or a string with an unknown unit letter ("1x"), must raise ValueError.
7. Lowercase units only; uppercase must raise ValueError.
8. You may use `re`. No other imports. Return an int.
