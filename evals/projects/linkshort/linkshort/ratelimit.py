"""Per-client rate limiting: an in-memory token bucket.

Counters live in this process only, so a restart gives every client a full
bucket again."""
import time

CAPACITY = 30          # requests a client may burst
REFILL_PER_SECOND = 0.5


class RateLimiter:
    def __init__(self, now=time.monotonic):
        self.now = now
        self.buckets = {}  # client key -> (tokens, last refill time)

    def allow(self, client):
        tokens, last = self.buckets.get(client, (CAPACITY, self.now()))
        t = self.now()
        tokens = min(CAPACITY, tokens + (t - last) * REFILL_PER_SECOND)
        if tokens < 1:
            self.buckets[client] = (tokens, t)
            return False
        self.buckets[client] = (tokens - 1, t)
        return True
