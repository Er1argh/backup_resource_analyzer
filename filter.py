import re
from urllib.parse import urlparse
import ipaddress


def is_mixed_or_invalid_domain(domain: str) -> bool:
    if not domain or domain == "-":
        return False

    domain = domain.lstrip("*.")

    if (
            re.search(r'[^a-zA-Zа-яА-ЯёЁ0-9.-]', domain)
            or "." not in domain
            or domain.startswith(".")
            or domain.endswith(".")
            or ".." in domain
    ):
        return True

    labels = domain.split(".")

    for label in labels:
        if label.startswith("-") or label.endswith("-"):
            return True

    has_latin = bool(re.search(r'[a-zA-Z]', domain))
    has_cyrillic = bool(re.search(r'[а-яА-ЯёЁ]', domain))

    if has_latin and has_cyrillic:
        return True

    return False


def requires_manual_review(url: str, dns: str = "") -> bool:
    """Return True if the URL or DNS *cannot* be blocked by simple domain rules."""

    if dns and dns != "-":
        if is_mixed_or_invalid_domain(dns):
            return True

    if not url or url == "-":
        return False

    u = urlparse(url)

    hostname = u.hostname or ""

    if is_mixed_or_invalid_domain(hostname):
        return True

    scheme = u.scheme.lower()

    if scheme == "https": return True
    if scheme != "http": return False

    if u.hostname:
        try:
            ipaddress.ip_address(u.hostname)
            return True
        except ValueError:
            pass

    path = u.path.strip()

    if path and path != "/": return True
    if u.query or u.fragment: return True

    return False
