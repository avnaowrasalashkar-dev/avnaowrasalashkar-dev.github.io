import html
import json
import re
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

FEED_URL = "https://alashkarnaowras.blogspot.com/feeds/posts/default?alt=json&max-results=36"
OUTPUT = Path("naowras-articles.json")
SITEMAP = Path("sitemap.xml")


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


class SafeHTMLExtractor(HTMLParser):
    BLOCKED = {"script", "style", "iframe", "object", "embed", "form", "input", "button"}
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.block_depth = 0

    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        if tag in self.BLOCKED:
            self.block_depth += 1
            return
        if self.block_depth:
            return

        safe_attrs = []
        for name, value in attrs:
            name = name.lower()
            value = value or ""
            if name.startswith("on") or name == "style":
                continue
            if name in {"href", "src"}:
                scheme = urlsplit(value.strip()).scheme.lower()
                allowed_schemes = {"http", "https", "mailto"} if name == "href" else {"http", "https"}
                if scheme and scheme not in allowed_schemes:
                    continue
            if name in {"srcdoc", "action", "formaction"}:
                continue
            if name == "href" and tag == "a":
                safe_attrs.append((name, value))
            elif tag == "img" and name in {"src", "alt", "title", "width", "height"}:
                safe_attrs.append((name, value))
            elif tag == "a" and name in {"href", "title"}:
                safe_attrs.append((name, value))

        if tag == "a":
            safe_attrs.append(("target", "_blank"))
            safe_attrs.append(("rel", "noopener noreferrer"))
        if tag == "img":
            safe_attrs.append(("loading", "lazy"))
            safe_attrs.append(("decoding", "async"))

        attrs_text = "".join(
            f' {name}="{html.escape(value, quote=True)}"' for name, value in safe_attrs
        )
        self.parts.append(f"<{tag}{attrs_text}>")

    def handle_endtag(self, tag):
        tag = tag.lower()
        if tag in self.BLOCKED:
            if self.block_depth:
                self.block_depth -= 1
            return
        if self.block_depth:
            return
        if tag not in self.VOID:
            self.parts.append(f"</{tag}>")

    def handle_data(self, data):
        if not self.block_depth:
            self.parts.append(html.escape(data))


def strip_html(raw):
    parser = TextExtractor()
    parser.feed(raw or "")
    return re.sub(r"\s+", " ", " ".join(parser.parts)).strip()


def sanitize_html(raw):
    parser = SafeHTMLExtractor()
    parser.feed(raw or "")
    return "".join(parser.parts)


def extract_thumbnail(entry, content):
    media_thumbnail = entry.get("media$thumbnail")
    if isinstance(media_thumbnail, dict):
        thumbnail_url = media_thumbnail.get("url", "").strip()
        if urlsplit(thumbnail_url).scheme.lower() in {"http", "https"}:
            return upgrade_blogger_image_url(thumbnail_url)

    match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', content, re.IGNORECASE)
    if match:
        thumbnail_url = match.group(1).strip()
        if urlsplit(thumbnail_url).scheme.lower() in {"http", "https"}:
            return upgrade_blogger_image_url(thumbnail_url)

    return ""


def upgrade_blogger_image_url(url):
    parsed = urlsplit(url)
    if parsed.hostname not in {"blogger.googleusercontent.com", "lh3.googleusercontent.com"}:
        return url

    path = re.sub(
        r"/(?:s\d+(?:-[A-Za-z0-9]+)*|w\d+-h\d+(?:-[A-Za-z0-9]+)*)(?=/)",
        "/s1600",
        parsed.path,
    )
    return parsed._replace(path=path).geturl()


def arabic_date(iso):
    if not iso:
        return ""
    months = [
        "", "كانون الثاني", "شباط", "آذار", "نيسان", "أيار", "حزيران",
        "تموز", "آب", "أيلول", "تشرين الأول", "تشرين الثاني", "كانون الأول",
    ]
    try:
        date = datetime.fromisoformat(iso.replace("Z", "+00:00"))
        return f"{months[date.month]} {date.year}"
    except ValueError:
        return iso[:10]


def fetch_feed():
    request = urllib.request.Request(
        FEED_URL,
        headers={"User-Agent": "GitHub-Actions-Blogger-Sync/1.0"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def main():
    feed = fetch_feed()
    entries = feed.get("feed", {}).get("entry", [])
    articles = []

    for index, entry in enumerate(entries):
        content = entry.get("content", {}).get("$t") or entry.get("summary", {}).get("$t") or ""
        text = strip_html(content)
        thumbnail = extract_thumbnail(entry, content)
        alternate = next(
            (link.get("href") for link in entry.get("link", []) if link.get("rel") == "alternate"),
            "https://alashkarnaowras.blogspot.com/",
        )
        published = entry.get("published", {}).get("$t") or entry.get("updated", {}).get("$t") or ""
        categories = [category.get("term") for category in entry.get("category", []) if category.get("term")]

        articles.append({
            "id": f"blog-{index}",
            "title": (entry.get("title", {}).get("$t") or "بدون عنوان").strip(),
            "source": "مدونة الأشقر نورس",
            "category": categories[0] if categories else "مقالات تحليلية",
            "date": arabic_date(published),
            "published": published,
            "summary": text[:155].rstrip() + ("…" if len(text) > 155 else ""),
            "thumbnail": thumbnail,
            "contentHtml": sanitize_html(content),
            "url": alternate,
        })

    if not articles:
        raise RuntimeError("Blogger feed returned no articles")

    serialized = json.dumps(articles, ensure_ascii=False, indent=2) + "\n"
    if OUTPUT.exists() and OUTPUT.read_text(encoding="utf-8") == serialized:
        return

    OUTPUT.write_text(serialized, encoding="utf-8")
    if SITEMAP.exists():
        sitemap = SITEMAP.read_text(encoding="utf-8")
        lastmod = datetime.now(timezone.utc).date().isoformat()
        updated, count = re.subn(
            r"<lastmod>[^<]*</lastmod>",
            f"<lastmod>{lastmod}</lastmod>",
            sitemap,
            count=1,
        )
        if count:
            SITEMAP.write_text(updated, encoding="utf-8")


if __name__ == "__main__":
    main()
