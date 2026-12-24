
"""
Publish the daily at1.in Bible verse image to Facebook and Instagram.
Image is hosted publicly on at1.in.
"""

import argparse
import datetime as dt
import json
import os
import sys
import time
from urllib.parse import quote

import requests

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))

GRAPH = "https://graph.facebook.com/v21.0"

SITE_URL = os.environ.get(
    "SITE_URL", "https://at1.in"
).rstrip("/")

PAGE_ID = os.environ.get("META_PAGE_ID", "")
PAGE_TOKEN = os.environ.get("META_PAGE_ACCESS_TOKEN", "")
IG_USER_ID = os.environ.get("META_INSTAGRAM_ACCOUNT_ID", "")

TAGS = "#BibleVerse #DailyVerse #VerseOfTheDay #KJV #Faith"

ROOT = os.path.dirname(os.path.abspath(__file__))


# --------------------------------------------------
# DAILY IMAGE
# --------------------------------------------------

def image_path_for(day):
    return (
        f"images/{day.year}/"
        f"{day.month:02d}_{day.year}/"
        f"{day.isoformat()}.jpg"
    )


def image_url_for(day):
    return (
        f"{SITE_URL}/"
        f"{quote(image_path_for(day), safe='/')}"
    )


# --------------------------------------------------
# LOAD VERSE
# --------------------------------------------------

def load_verse(day):

    with open(
        os.path.join(ROOT, "verses.json"),
        encoding="utf-8"
    ) as file:

        verses = json.load(file)

    key = day.isoformat()

    if key not in verses:
        raise ValueError(
            f"No verse entry found in verses.json for {key}"
        )

    return verses[key]


# --------------------------------------------------
# CAPTION
# --------------------------------------------------

def caption_for(day, verse):

    lines = [
        f"“{verse['text']}”",
        f"— {verse['ref']}",
        ""
    ]

    if day.weekday() == 6:
        lines += [
            "✝ Today is the Lord’s Day — let’s go to church.",
            ""
        ]

    lines += [
        "Share this verse with someone who needs it 🙏",
        f"{SITE_URL}/verse/{day.isoformat()}/",
        "",
        TAGS
    ]

    return "\n".join(lines)


# --------------------------------------------------
# META API REQUEST
# --------------------------------------------------

def meta_post(endpoint, data, timeout=120):

    response = requests.post(
        f"{GRAPH}/{endpoint}",
        data=data,
        timeout=timeout
    )

    try:
        payload = response.json()

    except ValueError:
        payload = {
            "message": response.text[:500]
        }

    if not response.ok or "error" in payload:

        error = payload.get("error", {})

        message = (
            error.get("message")
            or payload.get("message")
            or f"HTTP {response.status_code}"
        )

        raise RuntimeError(
            f"Meta API error: {message}"
        )

    return payload


# --------------------------------------------------
# VERIFY PUBLIC IMAGE
# --------------------------------------------------

def verify_public_image(url):

    response = requests.get(
        url,
        stream=True,
        timeout=30,
        allow_redirects=True
    )

    try:

        response.raise_for_status()

        content_type = (
            response.headers.get("content-type", "")
            .split(";")[0]
            .lower()
        )

        if content_type not in (
            "image/jpeg",
            "image/jpg"
        ):

            raise RuntimeError(
                f"Image did not return JPEG: {content_type}"
            )

    finally:
        response.close()


# --------------------------------------------------
# FACEBOOK PUBLISHING
# --------------------------------------------------

def post_facebook(image_url, caption):

    return meta_post(
        f"{PAGE_ID}/photos",
        {
            "url": image_url,
            "message": caption,
            "published": "true",
            "access_token": PAGE_TOKEN
        }
    )


# --------------------------------------------------
# INSTAGRAM PUBLISHING
# --------------------------------------------------

def post_instagram(image_url, caption):

    # STEP 1: Create Instagram media container

    created = meta_post(
        f"{IG_USER_ID}/media",
        {
            "image_url": image_url,
            "caption": caption,
            "access_token": PAGE_TOKEN
        }
    )

    creation_id = created.get("id")

    if not creation_id:

        raise RuntimeError(
            "Instagram media creation returned no container ID"
        )

    # STEP 2: Wait until Instagram processes image

    status = {}

    for attempt in range(12):

        response = requests.get(
            f"{GRAPH}/{creation_id}",
            params={
                "fields": "status_code",
                "access_token": PAGE_TOKEN
            },
            timeout=30
        )

        try:
            status = response.json()
        except ValueError:
            raise RuntimeError(
                f"Invalid Instagram status response: {response.text[:500]}"
            )

        if not response.ok or "error" in status:
            raise RuntimeError(
                f"Instagram status check failed: {status}"
            )

        status_code = status.get("status_code")

        if status_code == "FINISHED":
            break

        if status_code in ("ERROR", "EXPIRED"):
            raise RuntimeError(
                f"Instagram container processing failed: {status}"
            )

        time.sleep(5)

    else:

        raise RuntimeError(
            f"Instagram container not ready: {status}"
        )

    # STEP 3: Publish Instagram media

    published = meta_post(
        f"{IG_USER_ID}/media_publish",
        {
            "creation_id": creation_id,
            "access_token": PAGE_TOKEN
        }
    )

    return {
        "creation_id": creation_id,
        "published": published
    }


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    parser = argparse.ArgumentParser(
        description="Publish at1.in daily Bible verse."
    )

    parser.add_argument(
        "--date",
        help="Date YYYY-MM-DD (default: today IST)"
    )

    parser.add_argument(
        "--dry-run",
        action="store_true"
    )

    parser.add_argument(
        "--only",
        default="facebook,instagram",
        help="facebook,instagram"
    )

    args = parser.parse_args()

    day = (
        dt.date.fromisoformat(args.date)
        if args.date
        else dt.datetime.now(IST).date()
    )

    verse = load_verse(day)

    image_url = image_url_for(day)

    caption = caption_for(day, verse)

    platforms = [
        item.strip().lower()
        for item in args.only.split(",")
        if item.strip()
    ]

    allowed = {"facebook", "instagram"}

    unknown = sorted(set(platforms) - allowed)

    if unknown:
        raise ValueError(
            f"Unsupported platforms: {', '.join(unknown)}"
        )

    if not platforms:
        raise ValueError("No publishing platform selected")

    print(f"Date (IST): {day}")
    print(f"Image: {image_url}")
    print(f"Verse: {verse['ref']}")
    print("\nCaption:\n" + caption)

    # DRY RUN

    if args.dry_run:

        verify_public_image(image_url)

        print(
            "\nDRY RUN SUCCESS: "
            "Image is publicly accessible. Nothing published."
        )

        return

    # CHECK SECRETS

    required = {
        "META_PAGE_ID": PAGE_ID,
        "META_PAGE_ACCESS_TOKEN": PAGE_TOKEN,
        "META_INSTAGRAM_ACCOUNT_ID": IG_USER_ID
    }

    missing = [
        name
        for name, value in required.items()
        if not value
    ]

    if missing:
        raise RuntimeError(
            "Missing GitHub Actions secrets: "
            + ", ".join(missing)
        )

    verify_public_image(image_url)

    # PUBLISH TO SELECTED PLATFORMS

    posters = {
        "facebook": post_facebook,
        "instagram": post_instagram
    }

    failures = []

    for platform in platforms:

        try:

            result = posters[platform](
                image_url,
                caption
            )

            print(
                f"{platform.upper()} SUCCESS: "
                f"{json.dumps(result, ensure_ascii=False)}"
            )

        except Exception as exc:

            print(
                f"{platform.upper()} FAILED: {exc}"
            )

            failures.append(platform)

    if failures:

        sys.exit(
            "Publishing failed for: "
            + ", ".join(failures)
        )

    print("\nALL SELECTED PLATFORMS COMPLETED SUCCESSFULLY!")


if __name__ == "__main__":
    main()
