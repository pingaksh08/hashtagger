import os
import re
import json
import warnings
import requests
from typing import Dict, Any, List, Optional
from collections import Counter

warnings.filterwarnings("ignore")

SYSTEM_PROMPT = """You are HashTagger: an elite AI copywriter and social media growth strategist.
Your task is to analyze user input (article, idea, or draft) and produce high-converting social media content and hashtag matrices.

Return STRICT JSON only matching this schema:
{
  "summary": "Brief 1-sentence synopsis of the core hook",
  "twitter": {
    "hook_tweet": "Attention-grabbing tweet < 250 chars with 1-2 key tags",
    "thread": [
      "Tweet 1 (Core context & value)",
      "Tweet 2 (Actionable insight / data)",
      "Tweet 3 (Key takeaway)",
      "Tweet 4 (Call to Action)"
    ],
    "hashtags": ["#Tag1", "#Tag2"]
  },
  "linkedin": {
    "headline": "Scroll-stopping first line with bold premise",
    "body": "Formatted body with line breaks, bullet points, and actionable takeaways",
    "cta": "Engaging question or prompt inviting comments",
    "hashtags": ["#Tag1", "#Tag2", "#Tag3", "#Tag4"]
  },
  "instagram": {
    "caption": "Visually appealing caption with emojis and conversational tone",
    "hashtags_high_reach": ["#Tag1", "#Tag2", "#Tag3"],
    "hashtags_niche": ["#NicheTag1", "#NicheTag2", "#NicheTag3"],
    "hashtags_community": ["#Community1", "#Community2"]
  },
  "hashtag_matrix": {
    "trending": ["#Tag1", "#Tag2", "#Tag3", "#Tag4", "#Tag5"],
    "niche": ["#Tag6", "#Tag7", "#Tag8", "#Tag9", "#Tag10"],
    "all_combined": "#Tag1 #Tag2 #Tag3 #Tag4 #Tag5 #Tag6 #Tag7 #Tag8 #Tag9 #Tag10"
  }
}"""

def _call_gemini(api_key: str, content: str, tone: str) -> Dict[str, Any]:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    prompt = f"{SYSTEM_PROMPT}\n\nTone of voice: {tone}\n\nContent to analyze:\n{content[:6000]}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"}
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    raw_text = data["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(raw_text)

def _call_groq(api_key: str, content: str, tone: str) -> Dict[str, Any]:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Tone: {tone}\n\nContent:\n{content[:6000]}"}
        ],
        "response_format": {"type": "json_object"}
    }
    resp = requests.post(url, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    data = resp.json()
    return json.loads(data["choices"][0]["message"]["content"])

def _call_ollama(content: str, tone: str, model: str = "llama3") -> Dict[str, Any]:
    url = "http://localhost:11434/api/generate"
    prompt = f"{SYSTEM_PROMPT}\n\nTone: {tone}\n\nContent:\n{content[:4000]}\n\nRespond with strict JSON only."
    resp = requests.post(url, json={"model": model, "prompt": prompt, "stream": False, "format": "json"}, timeout=45)
    resp.raise_for_status()
    return json.loads(resp.json()["response"])

def _offline_fallback(content: str, tone: str) -> Dict[str, Any]:
    """Smart rule-based generation with zero external APIs."""
    clean = re.sub(r'[^a-zA-Z0-9\s]', '', content)
    words = [w.capitalize() for w in clean.split() if len(w) > 3 and w.lower() not in {
        'that', 'with', 'from', 'this', 'have', 'were', 'will', 'your', 'about', 'more', 'their', 'which', 'there'
    }]
    top_words = [w for w, _ in Counter(words).most_common(12)] or ["Growth", "Innovation", "Tech", "Startup", "AI"]

    tags = [f"#{w}" for w in top_words]
    summary = content.strip().split("\n")[0][:180] or "Essential strategies and high-impact insights for modern growth."
    
    first_few = " ".join(content.split()[:30])

    return {
        "summary": summary,
        "twitter": {
            "hook_tweet": f"🚨 Most people overlook this:\n\n{first_few}...\n\nA short breakdown 👇",
            "thread": [
                f"1/ The core challenge:\n{first_few}",
                f"2/ Why this matters:\nLeveraging focus and execution beats over-engineering every time.",
                f"3/ Key takeaway:\nIterate fast, validate directly with real users, and cut the friction.",
                f"4/ Found this valuable? Bookmark for later & share your perspective below."
            ],
            "hashtags": tags[:3]
        },
        "linkedin": {
            "headline": f"The unspoken truth about {top_words[0] if top_words else 'modern strategy'}:",
            "body": f"Here is what the best teams do differently:\n\n• Focus on core utility rather than complex setups\n• Automate repetitive workflows from Day 1\n• Deliver measurable value upfront\n\n{first_few}...\n\nSimplifying your approach is usually the competitive advantage.",
            "cta": "What has been your biggest learning here? Let's discuss in the comments.",
            "hashtags": tags[:5]
        },
        "instagram": {
            "caption": f"💡 Quick perspective shift:\n\n{summary}\n\nDouble tap if you agree. Save this for your next project session 📌",
            "hashtags_high_reach": tags[:4],
            "hashtags_niche": tags[4:8] if len(tags) > 7 else [f"#{w}Tips" for w in top_words[:3]],
            "hashtags_community": tags[8:12] if len(tags) > 11 else ["#CommunityFirst", "#BuildInPublic"]
        },
        "hashtag_matrix": {
            "trending": tags[:5],
            "niche": tags[5:10] if len(tags) >= 10 else [f"#{w}Life" for w in top_words[:4]],
            "all_combined": " ".join(tags)
        }
    }

def generate_social_bundle(
    content: str,
    tone: str = "bold",
    provider: str = "auto",
    gemini_key: Optional[str] = None,
    groq_key: Optional[str] = None
) -> Dict[str, Any]:
    """Generates the multi-platform social pack using best available free resource."""
    gemini_key = gemini_key or os.getenv("GEMINI_API_KEY")
    groq_key = groq_key or os.getenv("GROQ_API_KEY")

    # 1. Try Gemini
    if (provider in ["auto", "gemini"]) and gemini_key:
        try:
            return _call_gemini(gemini_key, content, tone)
        except Exception:
            if provider == "gemini":
                raise

    # 2. Try Groq
    if (provider in ["auto", "groq"]) and groq_key:
        try:
            return _call_groq(groq_key, content, tone)
        except Exception:
            if provider == "groq":
                raise

    # 3. Try Local Ollama
    if provider in ["auto", "ollama"]:
        try:
            return _call_ollama(content, tone)
        except Exception:
            if provider == "ollama":
                raise

    # 4. Fallback: Offline Heuristic Engine (100% Free, zero config)
    return _offline_fallback(content, tone)
