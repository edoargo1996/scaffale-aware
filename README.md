# Scaffale Aware (MVP locale, zero costi)

Prototipo completamente **in locale** per:
- analizzare foto/testo della dispensa;
- individuare prodotti in scadenza/scaduti;
- suggerire ricette antispreco;
- proporre riordino con link retailer italiani.

Nessuna API a pagamento: OCR locale con **Tesseract** + logica Python.

## Stack
- Python 3.11+
- FastAPI + Uvicorn
- Tesseract OCR (locale)
- Test con pytest

## 1) Setup dipendenze

### Ubuntu/Debian
```bash
sudo apt update
sudo apt install -y python3-venv tesseract-ocr tesseract-ocr-ita
```

### Ambiente Python
```bash
cd ~/business-projects/scaffale-aware
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

## 2) Avvio locale
```bash
cd ~/business-projects/scaffale-aware
source .venv/bin/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Apri:
- UI: `http://127.0.0.1:8000/`
- Healthcheck: `http://127.0.0.1:8000/health`

## 3) Come testare

### Test automatici
```bash
cd ~/business-projects/scaffale-aware
source .venv/bin/activate
pytest -q
```

### Test manuale rapido (senza foto)
1. Apri `http://127.0.0.1:8000/`
2. Nel campo testo incolla ad esempio:
   ```
   Pasta Barilla scade 02/04/2026
   Tonno pinna gialla 01/04/2026
   Uova 05/04/2026
   ```
3. Clicca **Analizza**
4. Verifica output JSON con:
   - `items` (stato fresh/expiring/expired)
   - `recipes` ordinate per priorità antispreco
   - `reorder` con link Esselunga/Conad

### Test con foto
- Carica foto dispensa/etichette.
- Se OCR non riconosce bene, aggiungi testo nel box manuale (pipeline combinata).

## API principale
`POST /api/analyze` (multipart form):
- `image` (opzionale): file immagine
- `raw_text` (opzionale): testo OCR/manuale

Risposta:
```json
{
  "items": [],
  "recipes": [],
  "reorder": []
}
```

## Note MVP
- Il riconoscimento prodotti usa un vocabolario iniziale (pasta, riso, latte, uova, tonno, ecc.).
- Se la data non viene letta, viene stimata con shelf-life standard.
- Dataset ricette locale in `data/recipes.json`.

## Struttura progetto
```
app/
  main.py
  models.py
  services/
    ocr.py
    pantry.py
    recipe_engine.py
    reorder.py
  templates/index.html
  static/style.css
data/recipes.json
tests/test_core.py
requirements.txt
```
