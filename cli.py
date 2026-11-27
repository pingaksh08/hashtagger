#!/usr/bin/env python3
import sys
import warnings
warnings.filterwarnings("ignore")
import argparse
import json
from scraper import scrape_url
from generator import generate_social_bundle
from dotenv import load_dotenv

load_dotenv()

def main():
    parser = argparse.ArgumentParser(description="HashTagger CLI: Instant AI Social Posts & Hashtag Matrix")
    parser.add_argument("--url", help="URL of blog, article, or project to scrape")
    parser.add_argument("--file", help="Path to text or markdown file")
    parser.add_argument("--text", help="Raw input text or idea draft")
    parser.add_argument("--tone", default="bold", choices=["bold", "professional", "casual", "educational"], help="Tone of voice")
    parser.add_argument("--platform", default="all", choices=["all", "twitter", "linkedin", "instagram", "hashtags"], help="Target platform")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    
    args = parser.parse_args()

    content = ""
    if args.url:
        print(f"🌐 Fetching content from {args.url} via free Jina reader...", file=sys.stderr)
        content = scrape_url(args.url)
    elif args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            content = f.read()
    elif args.text:
        content = args.text
    else:
        # Check stdin
        if not sys.stdin.isatty():
            content = sys.stdin.read()
        else:
            parser.print_help()
            sys.exit(1)

    if not content.strip():
        print("Error: Input content is empty.", file=sys.stderr)
        sys.exit(1)

    print("⚡ Generating optimized social bundle...", file=sys.stderr)
    bundle = generate_social_bundle(content=content, tone=args.tone)

    if args.json:
        print(json.dumps(bundle, indent=2))
        return

    # Formatted terminal display
    print("\n" + "="*60)
    print("🚀 HASHTAGGER SOCIAL BUNDLE")
    print("="*60)
    print(f"📌 Summary: {bundle.get('summary', '')}\n")

    if args.platform in ["all", "twitter"]:
        tw = bundle.get("twitter", {})
        print("🐦 TWITTER / X THREAD:")
        print(f"Hook: {tw.get('hook_tweet')}\n")
        for tweet in tw.get("thread", []):
            print(f"  • {tweet}")
        print(f"Tags: {' '.join(tw.get('hashtags', []))}\n" + "-"*40)

    if args.platform in ["all", "linkedin"]:
        li = bundle.get("linkedin", {})
        print("💼 LINKEDIN POST:")
        print(f"Headline: {li.get('headline')}\n")
        print(li.get('body', ''))
        print(f"\nCTA: {li.get('cta')}")
        print(f"Tags: {' '.join(li.get('hashtags', []))}\n" + "-"*40)

    if args.platform in ["all", "instagram"]:
        ig = bundle.get("instagram", {})
        print("📸 INSTAGRAM / THREADS CAPTION:")
        print(ig.get('caption', ''))
        print(f"High Reach: {' '.join(ig.get('hashtags_high_reach', []))}")
        print(f"Niche: {' '.join(ig.get('hashtags_niche', []))}\n" + "-"*40)

    if args.platform in ["all", "hashtags"]:
        hm = bundle.get("hashtag_matrix", {})
        print("🏷️  HASHTAG MATRIX:")
        print(f"Trending: {' '.join(hm.get('trending', []))}")
        print(f"Niche:    {' '.join(hm.get('niche', []))}")
        print(f"Combined: {hm.get('all_combined', '')}\n" + "="*60)

if __name__ == "__main__":
    main()
