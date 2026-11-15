TASK: TTLCache (medium)

Answer with ONE fenced ```python block and nothing else outside the fence. No test code, no prose, no explanation.

Implement exactly this class:

class TTLCache:
    def __init__(self, capacity: int, ttl: float, clock=None):
        """clock is a zero-arg callable returning seconds; default time.monotonic."""
    def set(self, key, value) -> None: ...
    def get(self, key, default=None): ...
    def __len__(self) -> int: ...        # number of LIVE (non-expired) entries
    def stats(self) -> dict: ...         # keys: hits, misses, expirations, evictions

Rules:
1. capacity >= 1. ttl > 0 seconds.
2. set() inserts or updates; it always refreshes that key's expiry time and makes the key most-recently-used.
3. If inserting a NEW key would exceed capacity, evict the least-recently-used key first and count it in evictions.
4. get() on a live key returns the value, counts a hit, and marks the key most-recently-used.
5. get() on a missing key returns `default` and counts a miss.
6. get() on an expired key returns `default`, counts a miss AND an expiration, and removes the key.
7. len() must not count expired entries and must not mutate the stats counters.
8. set() on an existing key never evicts anything.
9. Import only `time`. The clock must be used for every time read (so tests can fake it).
