"""FastAPI app: JSON APIs under /api/ and the built React app from frontend/dist."""
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

app = FastAPI(title="Brightside Bakery")


@app.get("/api/health")
def health() -> dict:
    return {"status": "ok"}


_DIST = Path(__file__).resolve().parent / "frontend" / "dist"
if _DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_DIST), html=True), name="frontend")
