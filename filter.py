from urllib.parse import urlparse


def requires_manual_review(url: str) -> bool:
    """Return True if the URL *cannot* be blocked by simple domain rules (thus needs manual review).

    - Any HTTPS URL requires review.
    - Any HTTP URL with a non-empty path, query, or fragment requires review.
    - Simple HTTP domains (no path/query/fragment) do NOT require review.
    """
    if not url or url == "-":
        return False

    u = urlparse(url)
    scheme = u.scheme.lower()

    if scheme == "https":
        return True

    if scheme != "http":
        return False

    path = u.path.strip()

    if path and path != "/":
        return True

    if u.query or u.fragment:
        return True

    return False
