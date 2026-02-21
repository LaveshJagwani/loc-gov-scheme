from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.concurrency import run_in_threadpool
import uvicorn

from models import WorkerProfile, FindSchemesResponse, Scheme
from scrapers import get_all_schemes
from matcher import match_schemes

app = FastAPI(title="GovScheme Discovery Prototype")

# Static files and templates
# app.mount("/static", StaticFiles(directory="static"), name="static") # We'll create this folder
templates = Jinja2Templates(directory="templates")

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/find-schemes", response_model=FindSchemesResponse)
async def find_schemes(profile: WorkerProfile):
    # Run scraping in threadpool to avoid blocking
    try:
        scraped_schemes = await run_in_threadpool(get_all_schemes)
        
        if not scraped_schemes:
            return {
                "status": "success",
                "total_scraped": 0,
                "matched_schemes": []
            } or {"status": "success", "total_scraped": 0, "matched_schemes": [], "message": "No schemes found at the moment."}

        # Match and score
        matched = match_schemes(profile, scraped_schemes)
        
        return {
            "status": "success",
            "total_scraped": len(scraped_schemes),
            "matched_schemes": matched
        }
    except Exception as e:
        import logging
        logging.error(f"Error in find_schemes: {e}")
        return {
            "status": "error",
            "total_scraped": 0,
            "matched_schemes": [],
            "message": str(e)
        }

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
