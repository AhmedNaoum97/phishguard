"""Well-known sites that the model wrongly suspects, because phishers imitate them."""
from urllib.parse import urlparse

from ..features.extractor import normalize_url

# Exact domains only. Subdomains are left to the model on purpose: anyone can publish
# a page on sites.google.com or docs.google.com, and phishers do.
TRUSTED_SITES = frozenset({
    # International
    "amazon.com", "apple.com", "bbc.com", "chatgpt.com", "claude.ai", "cnn.com",
    "facebook.com", "github.com", "google.com", "instagram.com", "linkedin.com",
    "medium.com", "microsoft.com", "mozilla.org", "netflix.com", "office.com",
    "paypal.com", "python.org", "reddit.com", "spotify.com", "stackoverflow.com",
    "twitch.tv", "wikipedia.org", "x.com", "youtube.com", "zoom.us",
    # Norwegian
    "aftenposten.no", "altinn.no", "dnb.no", "finn.no", "helsenorge.no", "nav.no",
    "norge.no", "nrk.no", "ntnu.no", "politiet.no", "posten.no", "regjeringen.no",
    "ruter.no", "skatteetaten.no", "uio.no", "vg.no", "vipps.no",
})


def is_trusted(url: str) -> bool:
    url = normalize_url(url)
    # Tricks that make a URL look like it goes somewhere else than it does.
    if "@" in url or "\\" in url:
        return False
    # Links that carry another address inside them can redirect to it.
    rest = url.removeprefix("http://").lower()
    if any(mark in rest for mark in ("http:", "https:", "%3a", "//")):
        return False
    return urlparse(url).hostname in TRUSTED_SITES
