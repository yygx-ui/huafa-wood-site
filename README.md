# HUAMU INDUSTRIAL / HUAFA WOOD 双语独立站

Flask-based bilingual company website built from the supplied 2026-2027 catalogues.

## Run locally

```powershell
.\.venv\Scripts\Activate.ps1
python app.py
```

Open:

- Chinese: http://127.0.0.1:5000/zh/
- English: http://127.0.0.1:5000/en/

## Production preview

```powershell
.\start.ps1
```

This uses Waitress and serves at http://127.0.0.1:8000/zh/.

For a phone on the same Wi-Fi, use the LAN address printed by `start.ps1`
(for example, `http://192.168.1.50:8000/zh/`). Windows may require a
firewall rule that permits TCP port 8000 from the local network.

## GitHub Pages

The static build and deployment workflow is in:

- `scripts/build_static.py`
- `.github/workflows/pages.yml`

On every push to `main`, GitHub builds the bilingual pages and deploys them
through GitHub Pages. This produces a stable HTTPS link that does not depend
on the local computer or a temporary tunnel.

## Enquiries

The quote form stores enquiries in `instance/inquiries.sqlite3`. Before public deployment:

1. Set a private `SECRET_KEY` environment variable.
2. Configure the deployment or a small mail/webhook integration to notify the sales team.
3. Add a domain and HTTPS through the selected hosting provider.

## Rebuild catalogue assets

The original catalogue paths are encoded in `scripts/build_catalog_assets.py`.
Run the script with a Python environment that has `pypdf`, `pdfplumber` and
`Pillow`. It regenerates veneer data and the imagery under `static/images/`.
