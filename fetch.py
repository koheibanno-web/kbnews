"""Read the RSS feeds in FEEDS and write news.json (headline, short excerpt, source, link)."""
import calendar, html, json, re, sys, time
import feedparser

# (tab, source name, feed URL, items to keep). Edit freely; check each publisher's terms.
FEEDS = [
    ("diving", "Google ニュース", "https://news.google.com/rss/search?q=%E3%82%B9%E3%82%AD%E3%83%A5%E3%83%BC%E3%83%90%E3%83%80%E3%82%A4%E3%83%93%E3%83%B3%E3%82%B0%20OR%20%E3%83%80%E3%82%A4%E3%83%93%E3%83%B3%E3%82%B0%20-%E3%82%B9%E3%82%AB%E3%82%A4%E3%83%80%E3%82%A4%E3%83%93%E3%83%B3%E3%82%B0&hl=ja&gl=JP&ceid=JP:ja", 60),
    ("nolan", "Google ニュース", "https://news.google.com/rss/search?q=%E3%82%AF%E3%83%AA%E3%82%B9%E3%83%88%E3%83%95%E3%82%A1%E3%83%BC%E3%83%BB%E3%83%8E%E3%83%BC%E3%83%A9%E3%83%B3&hl=ja&gl=JP&ceid=JP:ja", 30),
    ("world", "BBCニュース", "https://feeds.bbci.co.uk/japanese/rss.xml", 15),
    ("japan", "Yahoo!ニュース", "https://news.yahoo.co.jp/rss/topics/domestic.xml", 10),
    ("japan", "NHK", "https://www.nhk.or.jp/rss/news/cat1.xml", 10),
    ("world", "Yahoo!ニュース", "https://news.yahoo.co.jp/rss/topics/world.xml", 10),
    ("business", "Yahoo!ニュース", "https://news.yahoo.co.jp/rss/topics/business.xml", 10),
    ("business", "NHK", "https://www.nhk.or.jp/rss/news/cat5.xml", 10),
    ("ent", "Yahoo!ニュース", "https://news.yahoo.co.jp/rss/topics/entertainment.xml", 15),
    ("sports", "Yahoo!ニュース", "https://news.yahoo.co.jp/rss/topics/sports.xml", 15),
    ("tech", "ITmedia", "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml", 20),
]

def image(e):
    """Picture supplied in the feed itself, if any."""
    found = e.get("media_thumbnail", []) + e.get("media_content", []) + [
        x for x in e.get("enclosures", []) if x.get("type", "").startswith("image/")]
    for x in found:
        url = x.get("url") or x.get("href") or ""
        if url.startswith("https://"):
            return url.replace("/ace/ws/240/", "/ace/ws/976/")
    return ""

def clean(text, limit=160):
    text = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", text or "")).split())
    return text if len(text) <= limit else text[:limit].rstrip() + "…"

stories, seen = [], set()
for tab, source, url, keep in FEEDS:
    feed = feedparser.parse(url, agent="kb-news/1.0")
    if not feed.entries:
        print(f"WARNING: nothing from {source}: {url}", file=sys.stderr)
    for rank, e in enumerate(feed.entries[:keep]):
        link, title = e.get("link", ""), clean(e.get("title"), 200)
        if not title or not link.startswith(("https://", "http://")) or link in seen:
            continue
        seen.add(link)
        summary, name = clean(e.get("summary")), source
        if tab in ("nolan", "diving"):  # Google News titles end in " - Publisher", and its summary only repeats them
            summary = ""
            name = e.get("source", {}).get("title") or source
            title = title.removesuffix(" - " + name)
        when = e.get("published_parsed") or e.get("updated_parsed")
        stories.append({"c": tab, "t": title, "s": summary, "src": name, "u": link,
                        "img": image(e), "at": calendar.timegm(when) if when else 0, "top": rank < 3 and tab not in ("nolan", "diving")})

if not stories:
    sys.exit("No stories fetched; keeping the previous site.")
stories.sort(key=lambda s: s["at"], reverse=True)
with open("public/news.json", "w", encoding="utf-8") as f:
    json.dump({"updated": int(time.time()), "stories": stories}, f, ensure_ascii=False)
print(len(stories), "stories")
