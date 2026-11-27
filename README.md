# HashTagger 🚀
> Automated AI Social Post & Hashtag Engine inspired by loot-drop.io #55

Built with 100% free resources:
- **Free Scraping**: Jina Reader (`https://r.jina.ai/<url>`) — converts any URL/article into clean markdown with zero API keys required.
- **Free AI Generation**: Supports Google Gemini API (free tier), Groq API (free tier), local Ollama (`localhost:11434`), and a built-in offline NLP rule engine fallback with zero keys.

## Quick Start

### 1. Launch Web App
```bash
cd /Users/ishu/hashtagger
./.venv/bin/python server.py
```
Open [http://localhost:8000](http://localhost:8000) in your browser.

### 2. Run via CLI
```bash
cd /Users/ishu/hashtagger
./.venv/bin/python cli.py --text "Launching our new micro-SaaS today. It automates Twitter and LinkedIn posts from any article link."
```
Or scrape a live URL directly:
```bash
./.venv/bin/python cli.py --url "https://news.ycombinator.com" --platform twitter
```

### 3. Autonomous RSS / Blog Watcher
Automatically monitors an RSS feed and saves ready-to-post drafts to `./generated_drafts`:
```bash
./.venv/bin/python auto_watch.py "https://news.ycombinator.com/rss"
```
