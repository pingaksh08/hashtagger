import re
import warnings
import requests
from typing import Optional

warnings.filterwarnings("ignore")

def scrape_url(url: str, timeout: int = 15) -> str:
    """
    Extracts clean readable text/markdown from any web URL using free resources:
    1. Primary: Jina Reader API (https://r.jina.ai/<url>) - completely free, no API key needed.
    2. Fallback: Direct requests with basic HTML-to-text regex stripping.
    """
    url = url.strip()
    if not url.startswith("http://") and not url.startswith("https://"):
        url = "https://" + url

    # Try Jina Reader (Free markdown extractor)
    try:
        jina_url = f"https://r.jina.ai/{url}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
            "Accept": "text/plain, text/markdown"
        }
        resp = requests.get(jina_url, headers=headers, timeout=timeout)
        if resp.status_code == 200 and len(resp.text.strip()) > 100:
            return resp.text.strip()
    except Exception:
        pass

    # Fallback: direct fetch & simple HTML strip
    try:
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        resp = requests.get(url, headers=headers, timeout=timeout)
        resp.raise_for_status()
        html = resp.text

        # Strip scripts, styles, and tags
        text = re.sub(r'<script.*?</script>', ' ', html, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<style.*?</style>', ' ', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<[^>]+>', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text[:4000]
    except Exception as e:
        raise RuntimeError(f"Failed to scrape URL {url}: {e}")
