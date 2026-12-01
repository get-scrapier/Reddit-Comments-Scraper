"""Reddit Comments Scraper: quickstart.

    export SCRAPIER_API_KEY=sk_live_...
    python examples/quickstart.py
"""
from scrapier_reddit_comments import RedditComments

post_url = "https://www.reddit.com/r/SUB/comments/REPLACE_ME/"

client = RedditComments()  # reads SCRAPIER_API_KEY

print(client.post_title(post_url),
      client.num_comments(post_url))

for comment in client.iter_comments(post_url, reply_limit=3,
                                    max_items=200):
    # the text is in contentText, the score in upvotes
    indent = "  " * comment["depth"]
    print(indent, comment["upvotes"], comment["contentText"][:60])
