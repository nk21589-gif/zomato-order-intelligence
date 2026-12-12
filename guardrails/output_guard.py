"""Output guard: mask personal data and remove links whose domain is not allow-listed."""
import re
from urllib.parse import urlparse

ALLOWED_DOMAINS = {"zomato.com", "support.zomato.com"}

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
CARD = re.compile(r"(?<!\d)(?:\d[ -]?){15}\d(?!\d)")       # sixteen digits, optional spaces or dashes
MOBILE = re.compile(r"(?<!\d)\d{10}(?!\d)")                 # ten digits
LINK = re.compile(r"https?://[^\s)\]]+")


def _domain_allowed(host):
    host = host.lower().split(":")[0]
    return any(host == d or host.endswith("." + d) for d in ALLOWED_DOMAINS)


def guard(text):
    out = EMAIL.sub("[email removed]", text)
    out = CARD.sub("[card number removed]", out)      # card first, so its digits are not read as a phone number
    out = MOBILE.sub("[phone removed]", out)

    def fix_link(m):
        host = urlparse(m.group(0)).hostname or ""
        return m.group(0) if _domain_allowed(host) else "[link removed]"

    return LINK.sub(fix_link, out)