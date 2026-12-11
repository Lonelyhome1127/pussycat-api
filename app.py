from fastapi import FastAPI, Query, Header, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List, Optional
import time
import os

from checks import run_check

API_KEY   = os.getenv("API_KEY", "")
APP_NAME  = os.getenv("APP_NAME", "pussycat")
APP_VER   = os.getenv("APP_VERSION", "1.0.0")
MAX_BATCH = int(os.getenv("MAX_BATCH", "500"))

app = FastAPI(title=APP_NAME, version=APP_VER)
START_TS = time.time()


def require_key(x_api_key: str = Header(default="")):
    if x_api_key != API_KEY: raise HTTPException(401, "invalid api key")
    return True


def _to_prince(r: dict) -> dict:
    resp = str(r.get("Response","UNKNOWN")).upper().strip() or "UNKNOWN"
    chg = str(r.get("Charged","")).lower() == "true"
    appr = str(r.get("Approved","")).lower() == "true"
    price = str(r.get("Price","")).strip()
    ERR = ("NO_PRODUCT","CART_FAIL","CART_ERR","CHECKOUT_ERR","NO_SESSION_TOKEN",
           "TOKEN_FAIL","PROPOSAL","SUBMIT","RATE_LIMIT","NO_SITE","BAD_CARD",
           "EXC ","LOGIN_REQUIRED","ERROR","UNKNOWN")
    def w(status, message):
        out = {"status": status, "message": message}
        if price and price != "0.00 USD": out["price"] = price
        return out
    if any(m in resp for m in ERR): return w("ERROR", resp)
    if chg: return w("CHARGED", resp or "ORDER_PLACED")
    if appr: return w("APPROVED", resp)
    return w("DEAD", resp or "CARD_DECLINED")


@app.get("/shopifycharge")
@app.get("/charge")
async def shopifycharge(cc: str = Query(...), site: Optional[str] = None,
                        sites: Optional[str] = None, sk: Optional[str] = None,
                        plan: Optional[str] = None, gate: Optional[str] = None):
    parts = cc.split("|")
    if len(parts) != 4: raise HTTPException(400, "cc must be NUMBER|MM|YY|CVV")
    if site:
        site = site.replace("https://", "").replace("http://", "").rstrip("/")
    if sites:
        sites = ",".join(x.replace("https://","").replace("http://","").rstrip("/") for x in sites.split(","))
    if site:
        site = site.replace("https://", "").replace("http://", "").rstrip("/")
    r = await run_check(cc, site=site, sites=sites)
    return _to_prince(r)


@app.get("/")
async def root(cc: str = Query(...), site: Optional[str] = None,
               sites: Optional[str] = None):
    if site:
        site = site.replace("https://", "").replace("http://", "").rstrip("/")
    return await run_check(cc, site=site, sites=sites)


class CheckReq(BaseModel):
    items: List[str] = Field(..., min_length=1, max_length=MAX_BATCH)

@app.post("/check", dependencies=[Depends(require_key)])
async def check_batch(req: CheckReq):
    results = []
    for it in req.items:
        r = await run_check(it)
        results.append({"item": it,
                        "status": "ok" if r.get("Approved")=="True" else "bad",
                        "detail": r.get("Response","UNKNOWN")})
    return {"ok": True, "count": len(results), "results": results}


@app.get("/health")
def health():
    return {"ok": True, "uptime_s": int(time.time() - START_TS)}


@app.get("/status", dependencies=[Depends(require_key)])
def status():
    from proxies import PROXIES
    from sites import SITES
    return {"app": APP_NAME, "version": APP_VER,
            "uptime_s": int(time.time()-START_TS),
            "proxies": len(PROXIES), "sites": len(SITES),
            "max_batch": MAX_BATCH}
