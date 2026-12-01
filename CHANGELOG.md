# Changelog

All notable changes to `scrapier-reddit-comments` are recorded here.
This project follows [Semantic
Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-10-28

First release. Wraps the `reddit-comments` endpoint.

### Added

- `RedditComments` and `AsyncRedditComments`, with identical surfaces.
- `comments`, `iter_comments` and `comments_page`, bounded by `max_items` and `max_pages`, with a repeated-cursor guard so a server that re-serves a cursor cannot bill an endless loop.
- `bulk()` and `job()` for the v1 background job form, with `Job`/`AsyncJob` handles that poll, wait and reattach by id.
- A typed error hierarchy under `ScrapierError`, including `InsufficientCreditsError` carrying `.balance` and `.required`, and `RateLimitError` carrying `.retry_after`. 429/503/5xx and transport failures retry with jittered backoff; 400/401/404 and a 402 about the balance do not.
- `scrapier-reddit-comments` command-line tool, JSON-only on stdout.
- `fetch()` as an escape hatch for parameters not yet wrapped.
- `py.typed`, so type checkers see the annotations.

### Renamed parameters

The wire name is kept in `_params.py` and nowhere else:

- `url` for the wire's `urls`.

### Notes on the API

Measured against the live endpoint and documented in the README rather
than smoothed over:

- **``contentText`` and ``userUrl`` are camelCase while every other
field is snake_case.** Measured on a live row. Reaching for ``text``,
``body`` or ``content`` -- the names the rest of this catalogue uses --
gets you nothing.

- **The score is ``upvotes``, not ``score``.** Unlike
``scrapier-reddit-subreddit-posts``, which uses ``score`` and ``ups``.

- **``depth`` and ``parent_id`` make this a tree, not a list.** A
comment at depth 3 is a reply to a reply; averaging sentiment across the
flat list weights a long argument between two people the same as broad
agreement.

- **Compare :meth:`num_comments` with what you walked.** ``reply_limit``
defaults to 1, so a post with deep threads returns far fewer rows than
its comment count -- and that is the parameter, not a failure.

[0.1.0]: https://github.com/devscraper-007/scrapier-reddit-comments/releases/tag/v0.1.0
