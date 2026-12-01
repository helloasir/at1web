"""
Cloud version: posts today's Daily Bible Verse card to Facebook, Instagram and X.
Runs on GitHub Actions every day at 01:00 IST. Secrets come from environment variables.

Local test:  python post_daily.py --dry-run
             python post_daily.py --date 2027-03-28 --dry-run
Repo layout: images/YYYY/MM_YYYY/YYYY-MM-DD.jpg + verses.json (reference, text, theme, day)
"""
import argparse, datetime, json, os, sys
from urllib.parse import quote
import requests

HERE = os.path.dirname(os.path.abspath(__file__))
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
GRAPH = "https://graph.facebook.com/v21.0"
BRAND = "at1.in"
X_LIMIT = 280          # X counts any link as 23 characters

SITE_URL = os.environ.get("SITE_URL", "").rstrip("/")   # e.g. https://yourname.github.io/dailyverse
FB_PAGE_ID = os.environ.get("FB_PAGE_ID", "")
FB_PAGE_TOKEN = os.environ.get("FB_PAGE_TOKEN", "")
IG_USER_ID = os.environ.get("IG_USER_ID", "")
X_API_KEY = os.environ.get("X_API_KEY", "")
X_API_SECRET = os.environ.get("X_API_SECRET", "")
X_ACCESS_TOKEN = os.environ.get("X_ACCESS_TOKEN", "")
X_ACCESS_SECRET = os.environ.get("X_ACCESS_SECRET", "")



def link_for(d):
    """Link shown once in captions: that day's own page (https://at1.in/verse/YYYY-MM-DD/)."""
    return f"{SITE_URL}/verse/{d.isoformat()}/" if SITE_URL else BRAND
TAGS = "#BibleVerse #DailyVerse #VerseOfTheDay #KJV #Faith"


def load_verse(d):
    with open(os.path.join(HERE, "verses.json"), encoding="utf-8") as f:
        return json.load(f)[d.isoformat()]


def relative_path(d):
    # Instagram only accepts JPEG, so the cards are .jpg
    return f"images/{d.year}/{d.month:02d}_{d.year}/{d.isoformat()}.jpg"


def caption_for(d, v):
    """Full caption for Facebook and Instagram."""
    lines = [f"\u201c{v['text']}\u201d", f"\u2014 {v['ref']}", ""]
    if d.weekday() == 6:
        lines += ["\u271d Today is the Lord\u2019s Day \u2014 let\u2019s go to church.", ""]
    lines += ["Share this verse with someone who needs it \U0001F64F", link_for(d), "", TAGS]
    return "\n".join(lines)


def caption_for_x(d, v):
    """X allows 280 chars (any link counts as 23). The image carries the verse, so trim if needed."""
    link = link_for(d)
    tail = f"\n\n{link}\n\n#BibleVerse #DailyVerse"
    tail_len = len(tail) - len(link) + 23
    full = f"\u201c{v['text']}\u201d \u2014 {v['ref']}"
    if len(full) + tail_len <= X_LIMIT:
        return full + tail
    return f"Daily verse: {v['ref']}" + tail


def post_facebook(img, caption, rel):
    with open(img, "rb") as f:
        r = requests.post(f"{GRAPH}/{FB_PAGE_ID}/photos",
                          data={"message": caption, "access_token": FB_PAGE_TOKEN},
                          files={"source": f}, timeout=120)
    r.raise_for_status()
    return r.json()


def post_instagram(img, caption, rel):
    # Instagram needs a public JPEG URL: the image on your own website.
    url = f"{SITE_URL}/{quote(rel)}"
    c = requests.post(f"{GRAPH}/{IG_USER_ID}/media",
                      data={"image_url": url, "caption": caption, "access_token": FB_PAGE_TOKEN},
                      timeout=120)
    c.raise_for_status()
    p = requests.post(f"{GRAPH}/{IG_USER_ID}/media_publish",
                      data={"creation_id": c.json()["id"], "access_token": FB_PAGE_TOKEN},
                      timeout=120)
    p.raise_for_status()
    return p.json()


def post_x(img, caption, rel):
    import tweepy
    auth = tweepy.OAuth1UserHandler(X_API_KEY, X_API_SECRET, X_ACCESS_TOKEN, X_ACCESS_SECRET)
    media = tweepy.API(auth).media_upload(img)
    client = tweepy.Client(consumer_key=X_API_KEY, consumer_secret=X_API_SECRET,
                           access_token=X_ACCESS_TOKEN, access_token_secret=X_ACCESS_SECRET)
    return client.create_tweet(text=caption, media_ids=[media.media_id]).data


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date", help="YYYY-MM-DD (default: today in IST)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--only", default=os.environ.get("POST_TO", "facebook,instagram,x"),
                    help="comma list, e.g. x,facebook (use to retry only a failed platform)")
    a = ap.parse_args()

    d = datetime.date.fromisoformat(a.date) if a.date else datetime.datetime.now(IST).date()
    rel = relative_path(d)
    img = os.path.join(HERE, *rel.split("/"))
    if not os.path.exists(img):
        sys.exit(f"No image found for {d}: {img}")
    try:
        v = load_verse(d)
    except KeyError:
        sys.exit(f"No verse found for {d} in verses.json")
    caps = {"facebook": caption_for(d, v), "instagram": caption_for(d, v), "x": caption_for_x(d, v)}
    print(f"Date: {d} ({v['day']})\nImage: {rel}\n\n--- Facebook/Instagram caption ---\n{caps['facebook']}\n"
          f"\n--- X caption ({len(caps['x'])} chars incl. full link) ---\n{caps['x']}\n")
    if a.dry_run:
        print("Dry run, nothing posted.")
        return

    posters = {"facebook": post_facebook, "instagram": post_instagram, "x": post_x}
    failed = []
    for name in [p.strip() for p in a.only.split(",") if p.strip()]:
        try:
            print(f"{name}: OK {posters[name](img, caps[name], rel)}")
        except Exception as e:
            print(f"{name}: FAILED {e}")
            failed.append(name)
    if failed:
        sys.exit(f"Failed: {', '.join(failed)}")  # makes the GitHub run show red so you notice


if __name__ == "__main__":
    main()
