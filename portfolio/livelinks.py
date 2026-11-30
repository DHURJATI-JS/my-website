"""Live preview links: the "Live preview" button on a project card opens the project's running site.

The link comes from, in order:
  1. a link set by hand in /admin -> Repositories (settings.live_links), else
  2. the repository itself, checked on every sync: its GitHub "Website" field (About -> Website),
     else its GitHub Pages site, else a clearly labelled live / demo / preview link in its README.

A project's button can be switched off in /admin (settings.live_off); it only ever shows when a link
exists and is switched on. Only http(s) links are accepted, and a README link is only taken when its
own text says it is a live demo / preview (never a video, a badge host, GitHub itself or this site).
"""
from __future__ import annotations

import html as htmllib
import re
from typing import Any
from urllib.parse import urlsplit

from .config import settings
from .github import safe_url

_A_RE = re.compile(r"<a\b([^>]*)>(.*?)</a>", re.I | re.S)
_HREF_RE = re.compile(r"""\bhref\s*=\s*(["'])(.*?)\1""", re.I | re.S)
_ALT_RE = re.compile(r"""\balt\s*=\s*(["'])(.*?)\1""", re.I | re.S)
_TAG_RE = re.compile(r"<[^>]+>")
# What a README link's own text (or its badge's alt text) must say to count as the live site.
_LABEL_RE = re.compile(
    r"\b(live(\s+(demo|preview|site|app|version|website))?|demo|preview|try\s+(it|now)(\s+online)?"
    r"|play\s+(it|now|online)|launch\s+(the\s+)?app|open\s+(the\s+)?app)\b",
    re.I,
)
# Never a live site: code hosts, badge/image hosts and video sites (a "demo video" is not a live demo).
_SKIP_HOST_RE = re.compile(
    r"(^|\.)(github\.com|githubusercontent\.com|githubassets\.com|shields\.io|badgen\.net|forthebadge\.com"
    r"|youtube\.com|youtu\.be|vimeo\.com|loom\.com|icons8\.com|demolab\.com)$",
    re.I,
)
_readme_cache: dict[tuple, str] = {}

SOURCES = ("manual", "github", "pages", "readme")


def _readme_link(entry: dict[str, Any]) -> str:
    key = (entry.get("full_name") or entry.get("name"), entry.get("readme_sha"))
    if key not in _readme_cache:
        _readme_cache[key] = scan_readme(entry.get("readme_html") or "")
    return _readme_cache[key]


def scan_readme(fragment: str) -> str:
    """The first README link whose text says it is a live demo / preview ("" if none)."""
    own = (urlsplit(settings.site_url).hostname or "").lower() if settings.site_url else ""
    for attrs, inner in _A_RE.findall(fragment[:400_000]):
        match = _HREF_RE.search(attrs)
        raw = htmllib.unescape(match.group(2)).strip() if match else ""
        if not re.match(r"^https?://", raw, re.I):
            continue  # anchors, relative links, mailto: ...
        url = safe_url(raw)
        host = (urlsplit(url).hostname or "").lower()
        if not url or not host or host == own or _SKIP_HOST_RE.search(host):
            continue
        label = " ".join([htmllib.unescape(_TAG_RE.sub(" ", inner))]
                         + [htmllib.unescape(alt) for _, alt in _ALT_RE.findall(inner)])
        if _LABEL_RE.search(label):
            return url
    return ""


def auto_link(entry: dict[str, Any]) -> tuple[str, str]:
    """(link, source) found in the GitHub repository itself, or ("", "")."""
    home = safe_url(entry.get("homepage"))
    if home:
        return home, "github"
    if entry.get("has_pages"):
        owner, _, repo = (entry.get("full_name") or "").partition("/")
        if owner and repo:
            base = f"https://{owner.lower()}.github.io/"
            return (base if repo.lower() == f"{owner.lower()}.github.io" else f"{base}{repo}/"), "pages"
    link = _readme_link(entry)
    return (link, "readme") if link else ("", "")


def resolve(doc: dict[str, Any], entry: dict[str, Any]) -> dict[str, Any]:
    """Everything about one project's Live preview: the link to use, where it came from and whether
    the button is on. A link set in /admin wins over the repository's own."""
    name = (entry.get("name") or "").lower()
    prefs = doc["settings"]
    manual = safe_url((prefs.get("live_links") or {}).get(name))
    auto, source = auto_link(entry)
    url = manual or auto
    off = name in {str(n).lower() for n in prefs.get("live_off") or []}
    return {"url": url, "auto": auto, "source": "manual" if manual else source,
            "manual": bool(manual), "enabled": bool(url) and not off}
