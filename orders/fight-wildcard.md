TASK: wildcard_match (hard)

Answer with ONE fenced ```python block and nothing else outside the fence. No test code, no prose, no explanation.

Implement exactly this function:

def wildcard_match(s: str, p: str) -> bool:
    ...

Spec:
1. `*` matches any sequence of characters, including the empty sequence.
2. `?` matches exactly one character.
3. Matching is case-sensitive. No other characters are special — "." and "/" and "\\" are literal.
4. Both `s` and `p` can be empty. An empty pattern matches only an empty string.
5. Must handle len(s) and len(p) up to 2000 without RecursionError and in well under 5 seconds (a naive pattern-by-pattern recursion will not survive).
6. No imports. Return a bool.
