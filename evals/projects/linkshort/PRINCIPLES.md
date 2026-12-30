# Design Principles — linkshort

The durable decision rules for this project, in priority order. When two
principles conflict, the earlier one wins.

## P1 — A link never breaks

**Rule:** When a change conflicts with an existing short link continuing to
resolve to the destination it was created for, the existing link wins.
**Because:** People print these links on posters and in books. A link that
changes meaning is worse than a link that never existed.
**Example:** We rejected letting users edit a link's destination after
creation; they create a new link instead.

## P2 — We do not track visitors

**Rule:** When a feature needs data about an individual visitor (IP address,
cookie, fingerprint, per-person history), we ship an aggregate version or
drop the feature.
**Because:** The people clicking never agreed to anything. Customers choose
us because their audience is not being profiled.
**Example:** The dashboard shows clicks per link per day and nothing finer.

## P3 — One process, one file

**Rule:** When a feature would need a second service (Redis, a queue, a
separate worker), we find a way to do it in-process or in the SQLite file,
or we drop it.
**Because:** Most installs are run by one person on one small server. Every
extra moving part is an outage they have to debug alone.
**Example:** The rate limiter is an in-memory token bucket, not a Redis
script.

## P4 — Measure before optimizing

**Rule:** When a performance change is proposed without a measurement that
shows the bottleneck, we measure first and merge nothing until we have.
**Because:** Our intuitions about where the time goes have been wrong more
often than right.
**Example:** A proposed switch to a faster JSON library was dropped when
profiling showed JSON was 1% of request time.

## P5 — Short beats pretty

**Rule:** When the look or readability of a code conflicts with its length,
the shorter code wins.
**Because:** The product is the shortness. Every extra character is paid by
every person who ever types the link.
**Example:** We kept upper and lower case in the alphabet even though some
letters look alike.

## Changelog

- @TODAY-90@ — Initial set, agreed with the maintainer.
