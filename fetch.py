"""Read the RSS feeds in FEEDS and write news.json (headline, short excerpt, source, link)."""
import calendar, html, json, re, sys, time
import feedparser

# (tab, source name, feed URL, items to keep). Edit freely; check each publisher's terms.
FEEDS = [
    ("japan", "The Japan Times", "https://www.japantimes.co.jp/feed/", 20),
    ("world", "BBC", "https://feeds.bbci.co.uk/news/world/rss.xml", 20),
    ("business", "BBC", "https://feeds.bbci.co.uk/news/business/rss.xml", 20),
    ("tech", "TechCrunch", "https://techcrunch.com/feed/", 20),
    ("ja", "NHK", "https://www.nhk.or.jp/rss/news/cat0.xml", 20),
    ("ja", "ITmedia", "https://rss.itmedia.co.jp/rss/2.0/news_bursts.xml", 15),
]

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
        when = e.get("published_parsed") or e.get("updated_parsed")
        stories.append({"c": tab, "t": title, "s": clean(e.get("summary")), "src": source, "u": link,
                        "at": calendar.timegm(when) if when else 0, "top": rank < 3})

if not stories:
    sys.exit("No stories fetched; keeping the previous site.")
stories.sort(key=lambda s: s["at"], reverse=True)
with open("public/news.json", "w", encoding="utf-8") as f:
    json.dump({"updated": int(time.time()), "stories": stories}, f, ensure_ascii=False)
print(len(stories), "stories")
