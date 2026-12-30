# linkshort

A small URL shortener: one Python process, one SQLite file, standard library
only.

- `linkshort/codes.py`: turns a link's numeric ID into its short code.
- `linkshort/ratelimit.py`: the in-memory token bucket that limits each client.
- `linkshort/cache.py`: the in-process LRU cache in front of the database.
- `bench/`: measurement scripts for cache hit rate and code length.
