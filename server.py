import os
import warnings
warnings.filterwarnings("ignore")
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional

from scraper import scrape_url
from generator import generate_social_bundle

app = FastAPI(title="HashTagger API", version="1.0.0")

class ScrapeRequest(BaseModel):
    url: str

class GenerateRequest(BaseModel):
    content: str
    tone: Optional[str] = "bold"
    provider: Optional[str] = "auto"
    gemini_key: Optional[str] = None
    groq_key: Optional[str] = None

@app.post("/api/scrape")
def api_scrape(req: ScrapeRequest):
    try:
        text = scrape_url(req.url)
        return {"success": True, "text": text}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/api/generate")
def api_generate(req: GenerateRequest):
    if not req.content or not req.content.strip():
        raise HTTPException(status_code=400, detail="Content cannot be empty.")
    try:
        bundle = generate_social_bundle(
            content=req.content,
            tone=req.tone or "bold",
            provider=req.provider or "auto",
            gemini_key=req.gemini_key,
            groq_key=req.groq_key
        )
        return {"success": True, "bundle": bundle}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Mount static folder
static_dir = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

@app.get("/")
def serve_index():
    index_file = os.path.join(static_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    return {"message": "HashTagger API is active. Put index.html in static/"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
