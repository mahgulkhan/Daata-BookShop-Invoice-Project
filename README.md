# Invoice System

A small web app for creating invoices, exporting them as **PDF** or **Excel**, and keeping a searchable history.

Built for bookshop clients. Supports three invoice templates:

| Template | Layout |
|---|---|
| Daata Book Shop | Subtotal, discount (% or Rs.), shipping, grand total |
| The Providers | Per-item discount %, single total |
| Hamza Traders | Cash memo with memo number, Rs./Ps. amount columns |

## Features
- Searchable book picker with a publisher filter. Picking a book fills in its rate.
- PDF export (signature tilted, totals at page bottom) and Excel export with live formulas
- Invoice history saved on the server (SQLite): open, edit, re-export, delete
- Optional password login

## Run locally
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python app.py                    # http://localhost:5000
```

## Settings (environment variables)
| Variable | Default | Purpose |
|---|---|---|
| `APP_PASSWORD` | empty (no login) | Set this before putting the app online |
| `APP_USER` | `admin` | Login username |
| `DB_PATH` | `invoices.db` | Where invoices are stored |
| `PORT` | `5000` | Server port |
| `LOG_LEVEL` | `INFO` | Logging level |

## Deploy
```bash
gunicorn app:app
```
Works on Render, Railway or PythonAnywhere. Use a persistent disk for `DB_PATH` and back it up.

## Project layout
```
app.py            routes and validation
db.py             SQLite storage
config.py         all settings
static/index.html frontend (catalog, templates, PDF/Excel export)
static/assets.js  letterhead images and signature (base64)
```

## Customising
- **Book prices:** edit `CATALOG` in `static/index.html`
- **Signature tilt:** `SIGN_TILT_DEG` in `static/index.html` (negative leans left)
- **New template:** add an entry to `TPL` in `static/index.html`

## API
`GET /api/invoices` · `POST /api/invoices` · `PUT /api/invoices/<id>` · `DELETE /api/invoices/<id>`
