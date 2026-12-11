import os, pathlib

def _load():
    raw = os.getenv("SITES", "").strip()
    if raw:
        return [s.strip() for s in raw.split(",") if s.strip()]
    p = pathlib.Path("sites.txt")
    if p.exists():
        return [ln.strip() for ln in p.read_text().splitlines()
                if ln.strip() and not ln.startswith("#")]
    return []

SITES = _load()
