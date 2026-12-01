"""Official Python client for the Scrapier ``reddit-comments`` endpoint.

Scrape a Reddit post's comments with their reply threads.

Walks a post's comments, fifty a page, with the author, the upvotes, the
thread depth and nested replies.

For deep threads with Reddit's "load more comments" expanded, use
``scrapier-reddit-comment-replies`` instead -- it is built for that and
this is not.

::

    from scrapier_reddit_comments import RedditComments

    client = RedditComments(api_key="sk_live_...")   # or $SCRAPIER_API_KEY

    print(client.post_title(post_url),
          client.num_comments(post_url))

    for comment in client.iter_comments(post_url, reply_limit=3,
                                        max_items=200):
        # the text is in contentText, the score in upvotes
        indent = "  " * comment["depth"]
        print(indent, comment["upvotes"], comment["contentText"][:60])

For many inputs at once there is ``client.bulk(...)``, which submits a
background job instead of paging.

:class:`AsyncRedditComments` is the same surface, awaited.

One package per endpoint: this one wraps ``reddit-comments`` and nothing
else. See the README for the other Scrapier endpoint packages.

Create a key at https://app.scrapier.io/dashboard/api-keys.
"""
from ._endpoints import ENDPOINT, ITEMS_KEY, SLUG, BULK_INPUT_KEY
from ._http import DEFAULT_BASE_URL, ENV_API_KEY, ENV_BASE_URL
from ._version import __version__
from .async_client import AsyncRedditComments
from .client import RedditComments
from .errors import (
    APIError,
    AuthenticationError,
    BadRequestError,
    ConfigurationError,
    InsufficientCreditsError,
    JobFailedError,
    NotFoundError,
    RateLimitError,
    ScrapeTimeoutError,
    ScrapierError,
    ServerError,
    ServiceUnavailableError,
    TransportError,
)
from .jobs import AsyncJob, Job
from .models import Page

__all__ = [
    "__version__",
    "RedditComments",
    "AsyncRedditComments",
    "Page",
    "Job",
    "AsyncJob",
    "ScrapierError",
    "ConfigurationError",
    "TransportError",
    "APIError",
    "BadRequestError",
    "AuthenticationError",
    "InsufficientCreditsError",
    "NotFoundError",
    "RateLimitError",
    "ServiceUnavailableError",
    "ScrapeTimeoutError",
    "ServerError",
    "JobFailedError",
    "DEFAULT_BASE_URL",
    "ENV_API_KEY",
    "ENV_BASE_URL",
    "ENDPOINT",
    "SLUG",
    "ITEMS_KEY",
    "BULK_INPUT_KEY",
]
