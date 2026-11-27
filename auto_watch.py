#!/usr/bin/env python3
"""
HashTagger Automated Watcher:
Monitors an RSS feed or local directory for new articles or markdown notes.
Automatically generates ready-to-publish social media packs for every new post.
"""
import os
import sys
import warnings
warnings.filterwarnings("ignore")
import time
import json
import xml.etree.ElementTree as ET
import requests
from pathlib import Path
from generator import generate_social_bundle
from scraper import scrape_url
from dotenv import load_dotenv

load_dotenv()

OUTPUT_DIR = Path("./generated_drafts")
OUTPUT_DIR.mkdir(exist_ok=True)
SEEN_FILE = Path(".seen_hashes.json")

def load_seen():
    if SEEN_FILE.exists():
        with open(SEEN_FILE, "r") as f:
            return set(json.load(f))
    return set()

def save_seen(seen):
    with open(SEEN_FILE, "w") as f:
        json.dump(list(seen), f)

def check_rss_feed(feed_url: str):
    print(f"📡 Checking RSS feed: {feed_url}...")
    seen = load_seen()
    resp = requests.get(feed_url, timeout=15)
    root = ET.fromstring(resp.content)

    items = root.findall(".//item")
    new_count = 0

    for item in items[:5]: # Check latest 5
        link = item.findtext("link")
        title = item.findtext("title")
        guid = item.findtext("guid") or link

        if not guid or guid in seen:
            continue

        print(f"✨ New article detected: {title}")
        try:
            content = scrape_url(link)
            bundle = generate_social_bundle(content=content, tone="bold")

            # Save draft
            safe_title = "".join(c if c.isalnum() else "_" for c in title)[:40]
            out_path = OUTPUT_DIR / f"{safe_title}.json"
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(bundle, f, indent=2)

            print(f"✅ Saved ready-to-post bundle to {out_path}")
            seen.add(guid)
            new_count += 1
        except Exception as e:
            print(f"⚠️ Error processing {link}: {e}")

    save_seen(seen)
    print(f"Done. Processed {new_count} new posts.")

if __name__ == "__main__":
    feed = sys.argv[1] if len(sys.argv) > 1 else "https://news.ycombinator.com/rss"
    check_rss_feed(feed)
