"""Pure link building for the BrowserBox Link app. No network, no logging."""
from urllib.parse import quote, urlsplit, urlunsplit

WEB = ("http", "https")


class LinkError(ValueError):
    pass


def _check_chars(value, what):
    if not isinstance(value, str) or not value.strip():
        raise LinkError("%s is empty" % what)
    if value != value.strip():
        raise LinkError("%s has leading or trailing whitespace" % what)
    if any(ord(c) < 33 or ord(c) == 127 for c in value):
        raise LinkError("%s has spaces or control characters" % what)


def check_target(target):
    _check_chars(target, "suspicious_url")
    parts = urlsplit(target)
    if parts.scheme.lower() not in WEB:
        raise LinkError("suspicious_url must start with http:// or https://")
    if not parts.hostname:
        raise LinkError("suspicious_url has no host")
    return target


def build(login_link, target):
    """Append url=<fully encoded target> to the login link, token untouched."""
    check_target(target)
    _check_chars(login_link, "login_link")
    parts = urlsplit(login_link)
    if parts.scheme.lower() not in WEB or not parts.hostname:
        raise LinkError("login_link must be an http(s) link with a host")
    if parts.fragment:
        raise LinkError("login_link has a # fragment; use the link as BrowserBox printed it")
    if "url=" in ("&" + parts.query):
        raise LinkError("login_link already has a url= parameter")
    extra = "url=" + quote(target, safe="")
    query = parts.query + "&" + extra if parts.query else extra
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, ""))
