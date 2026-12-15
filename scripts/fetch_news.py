"""Pull the latest Data & AI headlines from a few RSS/Atom feeds into data/news.json.

Standard library only, so the GitHub Action needs no installs.
A feed that fails is skipped; if every feed fails, the old file is kept.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path

FEEDS = [
    # (source name, category, feed url)
    ("Google Cloud", "data", "https://cloudblog.withgoogle.com/products/data-analytics/rss/"),
    ("Databricks", "data", "https://www.databricks.com/feed"),
    ("AWS Big Data", "data", "https://aws.amazon.com/blogs/big-data/feed/"),
    ("KDnuggets", "data", "https://www.kdnuggets.com/feed"),
    ("Hugging Face", "ai", "https://huggingface.co/blog/feed.xml"),
    ("Google AI", "ai", "https://blog.google/technology/ai/rss/"),
    ("OpenAI", "ai", "https://openai.com/news/rss.xml"),
    ("MIT Tech Review", "ai", "https://www.technologyreview.com/topic/artificial-intelligence/feed"),
    ("BAIR", "ai", "https://bair.berkeley.edu/blog/feed.xml"),
]
PER_FEED = 4
MAX_ITEMS = 30
OUT = Path(__file__).resolve().parent.parent / "data" / "news.json"
ATOM = "{http://www.w3.org/2005/Atom}"


def fetch(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "portfolio-news-bot/1.0"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def parse_date(text: str | None) -> datetime | None:
    if not text:
        return None
    text = text.strip()
    try:
        d = parsedate_to_datetime(text)
    except (TypeError, ValueError):
        try:
            d = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def clean(text: str | None) -> str:
    text = re.sub(r"<[^>]+>", "", text or "")
    return re.sub(r"\s+", " ", text).strip()[:180]


def parse(raw: bytes) -> list[tuple[str, str, datetime | None]]:
    root = ET.fromstring(raw)
    out = []
    for it in root.iter("item"):  # RSS 2.0
        out.append((clean(it.findtext("title")), (it.findtext("link") or "").strip(),
                    parse_date(it.findtext("pubDate") or it.findtext("{http://purl.org/dc/elements/1.1/}date"))))
    for e in root.iter(ATOM + "entry"):  # Atom
        link = ""
        for l in e.findall(ATOM + "link"):
            if l.get("rel", "alternate") == "alternate":
                link = l.get("href", "")
                break
        out.append((clean(e.findtext(ATOM + "title")), link.strip(),
                    parse_date(e.findtext(ATOM + "published") or e.findtext(ATOM + "updated"))))
    return out


def main() -> int:
    items, ok = [], 0
    for source, cat, url in FEEDS:
        try:
            entries = parse(fetch(url))
            ok += 1
        except Exception as exc:  # noqa: BLE001 - one bad feed must not stop the rest
            print(f"skip {source}: {exc}", file=sys.stderr)
            continue
        entries = [e for e in entries if e[0] and e[1].startswith("https://")]
        entries.sort(key=lambda e: e[2] or datetime.min.replace(tzinfo=timezone.utc), reverse=True)
        for title, link, d in entries[:PER_FEED]:
            items.append({"title": title, "url": link, "source": source, "category": cat,
                          "date": d.date().isoformat() if d else ""})
    if not ok or not items:
        print("no feeds reachable; keeping the old news.json", file=sys.stderr)
        return 0
    seen, uniq = set(), []
    for it in sorted(items, key=lambda i: i["date"], reverse=True):
        if it["url"] not in seen:
            seen.add(it["url"])
            uniq.append(it)
    data = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "items": uniq[:MAX_ITEMS]}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {len(data['items'])} items from {ok}/{len(FEEDS)} feeds")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
