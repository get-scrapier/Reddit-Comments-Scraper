[![Reddit Comments Scraper API by Scrapier](assets/banner.svg)](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=reddit-comments-scraper)

# Reddit Comments Scraper for Python

Scrape the comments on a Reddit post to JSON, with author, upvotes, depth and nested replies. Built on the [Scrapier API](https://scrapier.io?utm_source=github&utm_medium=referral&utm_content=reddit-comments-scraper):
one HTTPS request, no headless browser to run, no parser to maintain.

[![tests](https://github.com/get-scrapier/Reddit-Comments-Scraper/actions/workflows/test.yml/badge.svg)](https://github.com/get-scrapier/Reddit-Comments-Scraper/actions/workflows/test.yml)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue)](pyproject.toml)
[![Get a free API key](https://img.shields.io/badge/Get_a_free_API_key-F4511E)](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=reddit-comments-scraper)

[Quickstart](#quickstart) · [Fields](#what-it-does) · [CLI](#command-line) · [FAQ](#faq)

## Quickstart

1. Get an API key from the [Scrapier dashboard](https://app.scrapier.io/dashboard/api-keys?utm_source=github&utm_medium=referral&utm_content=reddit-comments-scraper). No credit card needed to start.
2. Install:

   ```bash
   pip install git+https://github.com/get-scrapier/Reddit-Comments-Scraper
   ```

3. Run:

```python
from scrapier_reddit_comments import RedditComments

client = RedditComments(api_key="sk_live_...")   # or set SCRAPIER_API_KEY

print(client.post_title(post_url),
      client.num_comments(post_url))

for comment in client.iter_comments(post_url, reply_limit=3,
                                    max_items=200):
    # the text is in contentText, the score in upvotes
    indent = "  " * comment["depth"]
    print(indent, comment["upvotes"], comment["contentText"][:60])
```

The same code is in [`examples/quickstart.py`](examples/quickstart.py).

## Use cases

- **Sentiment analysis**
- **Community research**
- **Voice-of-customer research**
- **NLP datasets**

## What it does

Walks a post's comments, fifty a page, with the author, the upvotes, the
thread depth and nested replies.

For deep threads with Reddit's "load more comments" expanded, use
``scrapier-reddit-comment-replies`` instead -- it is built for that and
this is not.

Wraps the `reddit-comments` endpoint, 50 rows a page.

## Three ways to call

```python
# 1. A list. For scripts and one-liners.
rows = client.comments(url, max_items=100)

# 2. A generator. Streams, so you can stop early and stop paying.
for row in client.iter_comments(url):
    handle(row)

# 3. A page at a time. You hold the cursor, so you can resume later.
page = client.comments_page(url)
save(page.items)
while page.has_more:
    page = client.comments_page(cursor=page.next_cursor)
    save(page.items)
```

A `Page` carries the rows plus the envelope:

```python
page.items          # the rows
page.next_cursor    # opaque string, or None
page.has_more       # bool
page.raw_responses  # upstream payloads, when raw_data=True
page.data           # the whole envelope
len(page)           # number of rows
```

## Also in the envelope

This endpoint returns more than rows. These read the extra payloads, one
request each:

- **`post_title()`** — The post these comments are on. Saves a second call when you are sweeping many posts.
- **`num_comments()`** — How many comments the post has in total -- compare it with what you walked to see how much you got.

## Fields you actually get back

Observed on live responses, not copied from a schema.

| Field | Notes |
|---|---|
| `comment_id`, `permalink` | identity |
| `contentText` | **the comment text** -- note the camelCase amid snake_case |
| `upvotes` | the score -- not ``score`` on this endpoint |
| `depth`, `parent_id`, `replies` | **where in the thread it sits** -- see the quirks |
| `author`, `author_avatar`, `userUrl` | who wrote it |
| `content_type` | what kind of row |
| `created_time` | when |
| `post_id`, `input_url`, `scraped_at` | echoes your input |

## Options

| Argument | What it does |
|---|---|
| `reply_limit` | How many replies to nest under each comment. Defaults to 1 -- raise it a little, or use ``scrapier-reddit-comment-replies`` for real depth. |
| `sort_order` | How Reddit orders the comments. Defaults to ``hot``. |

## Quirks worth knowing

**``contentText`` and ``userUrl`` are camelCase while every other field
is snake_case.** Measured on a live row. Reaching for ``text``, ``body``
or ``content`` -- the names the rest of this catalogue uses -- gets you
nothing.

**The score is ``upvotes``, not ``score``.** Unlike
``scrapier-reddit-subreddit-posts``, which uses ``score`` and ``ups``.

**``depth`` and ``parent_id`` make this a tree, not a list.** A comment
at depth 3 is a reply to a reply; averaging sentiment across the flat
list weights a long argument between two people the same as broad
agreement.

**Compare :meth:`num_comments` with what you walked.** ``reply_limit``
defaults to 1, so a post with deep threads returns far fewer rows than
its comment count -- and that is the parameter, not a failure.

## Controlling what you spend

Each page is a billable request, so bound a broad walk:

```python
client.comments(url, max_items=200)   # stop after 200 rows
client.comments(url, max_pages=5)     # stop after 5 requests
```

`max_items` truncates mid-page rather than buying another page to fill a
quota. Checking your balance is free:

```python
print(client.credits())
print(client.account())
```

## Async

`AsyncRedditComments` exposes every method `RedditComments` does, with
identical arguments.

```python
import asyncio
from scrapier_reddit_comments import AsyncRedditComments

async def main():
    async with AsyncRedditComments() as client:
        rows = await client.comments(url)

asyncio.run(main())
```

## Bulk jobs

For hundreds of inputs, submit one background job instead of paging:

```python
job = client.bulk([...], max_items=1000)   # up to 10,000 per input
print(job.job_id, job.status)

rows = job.wait(timeout=1800, poll_interval=5)
```

Reattach from another process with `client.job(job_id)`, then read
`job.data`.

Submits are deduplicated server-side on the request parameters, so an
identical submit returns the job the first one created — including when
that job **failed**. Vary a parameter to force a fresh attempt.

## Errors

Everything derives from `ScrapierError`, so one `except` can catch the
lot while you still get to be specific when it matters.

```python
from scrapier_reddit_comments import InsufficientCreditsError, RateLimitError, ScrapierError

try:
    rows = client.comments(url)
except InsufficientCreditsError as exc:
    print(f"out of credits: {exc.balance} left, {exc.required} needed")
except RateLimitError as exc:
    print(f"slow down for {exc.retry_after}s")
except ScrapierError as exc:
    print(f"something else: {exc}")
```

| Exception | When |
|---|---|
| `ConfigurationError` | no API key, or a reserved parameter was passed |
| `TransportError` | the request never got a response |
| `BadRequestError` | 400 — bad input |
| `AuthenticationError` | 401 — bad or missing key |
| `InsufficientCreditsError` | 402 with a balance — carries `.balance` and `.required` |
| `NotFoundError` | 404 |
| `RateLimitError` | 429 — carries `.retry_after` |
| `ScrapeTimeoutError` | 504 — the scrape itself ran out of time |
| `ServiceUnavailableError` | 503 |
| `ServerError` | 5xx |
| `JobFailedError` | a bulk job finished in `failed` — carries `.errors` |
| `APIError` | the base for anything with a status code |

429, 503, 5xx and transport failures are retried automatically with
jittered backoff that honours `Retry-After`. 400, 401, 404 and a 402
about your balance are not — retrying those only wastes time.

## Command line

```bash
export SCRAPIER_API_KEY=sk_live_...

scrapier-reddit-comments <url> --max-items 50 --jsonl
```

JSON on stdout and nothing else, so it pipes. Global flags (`--api-key`,
`--base-url`, `--timeout`, `--jsonl`, `--indent`) work anywhere on the
line. Exit codes: `0` success, `2` usage or configuration, `3` API
error.

## Client reference

```python
RedditComments(
    api_key=None,        # falls back to $SCRAPIER_API_KEY
    base_url=None,       # falls back to $SCRAPIER_BASE_URL, then the default
    timeout=180.0,
    max_retries=3,       # for 429/503/5xx and transport failures
    http_client=None,    # bring your own httpx.Client
)
```

The key is sent in the `X-API-Key` header only — never in a URL or a
request body, so it will not end up in a proxy log.

Every call also accepts `method="GET"` if you would rather the
parameters went in the query string, `use_proxy=True` to route the
scrape through Scrapier's proxy pool, and `raw_data=True` to get the
upstream payloads instead of parsed rows.

Python 3.9+. The only dependency is `httpx`. Ships `py.typed`.

## FAQ

### Is this Reddit Comments Scraper free?
The client code is MIT-licensed. It needs a Scrapier API key, and requests are
billed in credits; failed requests are not billed. See
[pricing](https://scrapier.io/pricing?utm_source=github&utm_medium=referral&utm_content=reddit-comments-scraper). You can start without a credit card.

### Do I need proxies or a headless browser?
No. The scrape runs on Scrapier's servers and returns JSON.

### How do I scrape in bulk?
Use [bulk jobs](#bulk-jobs): submit many inputs as one background job, then `job.wait()`.

### Can an AI agent use this?
Yes. See [`AGENTS.md`](AGENTS.md), or connect the
[Scrapier MCP server](https://docs.scrapier.io/ai/mcp/?utm_source=github&utm_medium=referral&utm_content=reddit-comments-scraper).

## More from Scrapier

180+ endpoints across 35+ platforms: [browse them all](https://github.com/get-scrapier).

## Support

[Open an issue](https://github.com/get-scrapier/Reddit-Comments-Scraper/issues) or read the [docs](https://docs.scrapier.io/?utm_source=github&utm_medium=referral&utm_content=reddit-comments-scraper).

## License

MIT. See [LICENSE](LICENSE).
