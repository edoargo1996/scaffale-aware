from __future__ import annotations

from datetime import date
from pathlib import Path
import tempfile

from fastapi import FastAPI, File, UploadFile, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

from app.models import AnalysisResponse
from app.services.ocr import extract_text_safe
from app.services.pantry import parse_pantry_items
from app.services.recipe_engine import suggest_recipes
from app.services.reorder import build_reorder_suggestions

app = FastAPI(title="Scaffale Aware", version="0.1.0")

BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_pantry(
    image: UploadFile | None = File(default=None),
    image_base64: str | None = Form(default=None),
    raw_text: str | None = Form(default=None),
):
    text = raw_text or ""
    tmp_path: Path | None = None

    # Handle base64 captured from camera
    if image_base64 and image_base64.startswith('data:'):
        import base64
        header, b64data = image_base64.split(',', 1)
        media_type = header.split(';')[0].split(':')[1]  # e.g. image/jpeg
        ext = '.jpg' if 'jpeg' in media_type else '.png'
        tmp_path = Path(tempfile.mktemp(suffix=ext))
        tmp_path.write_bytes(base64.b64decode(b64data))
        text_from_image = extract_text_safe(tmp_path)
        text = (text + "\n" + text_from_image).strip()

    # Handle file upload (original behavior)
    elif image is not None:
        suffix = Path(image.filename or "upload.jpg").suffix or ".jpg"
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(await image.read())
            tmp_path = Path(tmp.name)
        text_from_image = extract_text_safe(tmp_path)
        text = (text + "\n" + text_from_image).strip()

    try:
        if tmp_path:
            tmp_path.unlink(missing_ok=True)
    except Exception:
        pass

    items = parse_pantry_items(text, today=date.today())
    recipes = suggest_recipes(items)
    reorder = build_reorder_suggestions(items)

    return AnalysisResponse(items=items, recipes=recipes, reorder=reorder)
