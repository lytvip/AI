#!/usr/bin/env python3
"""Free official market-data pipeline. Public sources only; failures logged, never fabricated.
Idempotent: one JSON per (source, as_of date); rerun overwrites same file, no duplicates.
"""
import json, re, sys, urllib.request, urllib.error
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).parent
DATA = ROOT / "data"
# Neutral UA: FRED throttles browser-like UA on fredgraph.csv (verified 2026-12-25)
UA = {"User-Agent": "market-data-pipeline/1.0 (personal research)", "Accept": "*/*"}
CST = timezone(timedelta(hours=8))

def now():
    return datetime.now(CST).isoformat(timespec="seconds")

def get(url, timeout=25, retries=1):
    last = None
    for _ in range(retries + 1):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read().decode("utf-8", "replace"), r.status, r.geturl()
        except Exception as e:
            last = e
    raise last

def save(source, as_of, payload):
    DATA.mkdir(parents=True, exist_ok=True)
    path = DATA / f"{source}_{as_of}.json"
    existed = path.exists()
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return str(path), existed

def base(source, url, note):
    return {"source": source, "url": url, "fetched_at": now(), "note": note, "status": "ok"}

# 1 TWSE 三大法人 BFI82U (JSON variant of official report)
def twse_bfi82u():
    url = "https://www.twse.com.tw/rwd/zh/fund/BFI82U?response=json&type=day"
    text, status, final = get(url)
    j = json.loads(text)
    # date field e.g. "115年12月24日" or stat
    raw_date = j.get("date") or j.get("title", "")
    m = re.search(r"(\d{4})(\d{2})(\d{2})", str(raw_date))
    if m:
        as_of = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
    else:
        m2 = re.search(r"(\d+)年(\d+)月(\d+)日", str(raw_date) + j.get("title",""))
        as_of = f"{int(m2.group(1))+1911}-{int(m2.group(2)):02d}-{int(m2.group(3)):02d}" if m2 else datetime.now(CST).strftime("%Y-%m-%d")
    p = base("twse_bfi82u", url, "TWSE三大法人買賣金額統計表,盘后公布;金额单位:新台币元(报表原值)")
    p.update(as_of=as_of, fields=j.get("fields"), data=j.get("data"), stat=j.get("stat"))
    if not j.get("data"):
        raise ValueError(f"empty data stat={j.get('stat')}")
    return as_of, p

# 1b TWSE 全市场日行情 STOCK_DAY_ALL -> 涨跌家数自算
def twse_breadth():
    # Note: this endpoint returns CSV even with response=json (verified 2026-12-25)
    url = "https://www.twse.com.tw/rwd/zh/afterTrading/STOCK_DAY_ALL?response=json"
    text, status, final = get(url)
    import csv, io
    rows = list(csv.reader(io.StringIO(text)))
    if len(rows) < 2:
        raise ValueError("empty csv")
    fields, data = rows[0], rows[1:]
    idx = next((i for i,f in enumerate(fields) if "漲跌" in f), None)
    up = down = flat = 0
    for r in data:
        try:
            v = float(str(r[idx]).replace(",", "").replace("+", ""))
        except Exception:
            continue
        if v > 0: up += 1
        elif v < 0: down += 1
        else: flat += 1
    raw = str(data[0][0]) if data else ""  # e.g. 1151224 (ROC)
    m = re.match(r"(\d{3})(\d{2})(\d{2})", raw)
    as_of = f"{int(m.group(1))+1911}-{m.group(2)}-{m.group(3)}" if m else datetime.now(CST).strftime("%Y-%m-%d")
    rows = data
    p = base("twse_breadth", url, "TWSE STOCK_DAY_ALL全市场(含ETF/權證等全部上市證券)漲跌家數自算;universe=全部上市證券,非普通股口径,引用须标注")
    p.update(as_of=as_of, total_rows=len(rows), up=up, down=down, flat=flat, fields=fields)
    return as_of, p

# 2 US Treasury TGA
def treasury_tga():
    url = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/dts/"
           "operating_cash_balance?sort=-record_date&page[size]=10&format=json")
    text, status, final = get(url)
    j = json.loads(text)
    rows = j.get("data") or []
    if not rows:
        raise ValueError("empty data")
    # Field trap: after 2022-04 close balance is open_today_bal; close_today_bal empty.
    series = [{"record_date": r.get("record_date"), "account_type": r.get("account_type"),
               "open_today_bal": r.get("open_today_bal"), "close_today_bal": r.get("close_today_bal")}
              for r in rows]
    tga = [r for r in series if r["account_type"] and "Treasury General Account" in r["account_type"]]
    closing = [r for r in tga if "Closing" in r["account_type"]]
    latest = closing[0] if closing else (tga[0] if tga else series[0])
    as_of = latest["record_date"]
    p = base("treasury_tga", url, "FiscalData DTS operating_cash_balance;单位:百万美元;2022-04后收盘余额读open_today_bal,close_today_bal为空(字段陷阱);日频滞后1工作日")
    p.update(as_of=as_of, latest=latest, series=series)
    return as_of, p

# 3 FRED OAS via fredgraph CSV (no key)
def fred_oas(series_id, name):
    start = (datetime.now(CST) - timedelta(days=3*365)).strftime("%Y-%m-%d")
    url = f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series_id}&cosd={start}"
    # FRED drip-throttles non-curl clients on fredgraph.csv (verified 2026-12-25:
    # urllib times out, curl returns in ~4s). Use curl subprocess for this source only.
    import subprocess
    r = subprocess.run(["curl", "-s", "--max-time", "30", url], capture_output=True, text=True)
    if r.returncode != 0 or not r.stdout:
        raise ValueError(f"curl failed rc={r.returncode} {r.stderr[:200]}")
    text = r.stdout
    lines = [l.strip() for l in text.strip().splitlines() if l.strip()]
    if len(lines) < 2 or "DATE" not in lines[0].upper() and "observation" not in lines[0].lower():
        raise ValueError(f"unexpected csv head: {lines[:2]}")
    pts = []
    for l in lines[1:]:
        parts = l.split(",")
        if len(parts) >= 2 and parts[1] not in (".", ""):
            try: pts.append({"date": parts[0], "value_pct": float(parts[1])})
            except ValueError: pass
    if not pts:
        raise ValueError("no numeric points")
    latest = pts[-1]
    p = base(name, url, "FRED ICE BofA OAS,%;无key CSV下载;ICE数据仅保留近3年且仅限内部使用,不得对外发布;日频滞后约1天")
    p.update(as_of=latest["date"], series_id=series_id, latest=latest, tail=pts[-30:], points=len(pts),
             history_start=pts[0]["date"])
    return latest["date"], p

# 4 JPX indices txt
def jpx_indices():
    url = "https://www.jpx.co.jp/market/indices/indices_stock_price3.txt"
    text, status, final = get(url)
    lines = [l for l in text.splitlines() if l.strip()]
    if len(lines) < 3:
        raise ValueError("too few lines")
    as_of = datetime.now(CST).strftime("%Y-%m-%d")
    # keep TOPIX-related and major lines verbatim + full raw archived in payload
    keep = [l for l in lines if any(k in l for k in ("TOPIX", "日経", "Prime", "グロース", "REIT"))]
    p = base("jpx_indices", url, "JPX官方指数txt,盘中至少1分钟延迟(日经225口径除外);含TOPIX及行业指数OHLC;涨跌家数/成交额不在此文件")
    p.update(as_of=as_of, header=lines[:3], matched_lines=keep[:60], raw_lines=len(lines))
    return as_of, p

# 5 A/HK static attempts (record gap honestly)
def sse_static():
    # SSE ETF list page is JS; try official weekly publication index search page static fetch
    url = "https://www.sse.com.cn/aboutus/mediacenter/conference/"
    text, status, final = get(url)
    has = "市场运行" in text or "conference" in text.lower()
    p = base("sse_static", url, "上交所静态页可达性探针;日频数据在JS页/接口,静态抓取取不到数值,仅记录可达性,不冒充数据")
    p.update(as_of=datetime.now(CST).strftime("%Y-%m-%d"), http_status=status, bytes=len(text), keyword_found=has)
    if status != 200:
        raise ValueError(f"http {status}")
    return p["as_of"], p

def szse_static():
    url = "https://www.szse.cn/market/index.html"
    text, status, final = get(url)
    p = base("szse_static", url, "深交所静态页可达性探针;中文日频数据由站内接口加载(需同站Referer),静态抓取取不到数值,仅记录可达性")
    p.update(as_of=datetime.now(CST).strftime("%Y-%m-%d"), http_status=status, bytes=len(text))
    if status != 200:
        raise ValueError(f"http {status}")
    return p["as_of"], p

def hkexnews_static():
    url = "https://www.hkexnews.hk/index_c.htm"
    text, status, final = get(url)
    p = base("hkexnews_static", url, "披露易首页JS渲染,静态抓取只有骨架,公告列表取不到;仅记录可达性,公告自动化需浏览器渲染/检索接口")
    p.update(as_of=datetime.now(CST).strftime("%Y-%m-%d"), http_status=status, bytes=len(text))
    if status != 200:
        raise ValueError(f"http {status}")
    return p["as_of"], p

JOBS = [
    ("twse_bfi82u", twse_bfi82u),
    ("twse_breadth", twse_breadth),
    ("treasury_tga", treasury_tga),
    ("fred_hy_oas", lambda: fred_oas("BAMLH0A0HYM2", "fred_hy_oas")),
    ("fred_ig_oas", lambda: fred_oas("BAMLC0A0CM", "fred_ig_oas")),
    ("jpx_indices", jpx_indices),
    ("sse_static", sse_static),
    ("szse_static", szse_static),
    ("hkexnews_static", hkexnews_static),
]

def main():
    only = sys.argv[1:] or None
    results = []
    for name, fn in JOBS:
        if only and name not in only:
            continue
        try:
            as_of, payload = fn()
            path, existed = save(name, as_of, payload)
            results.append({"source": name, "status": "ok", "as_of": as_of, "file": path, "overwrote": existed})
            print(f"OK   {name} as_of={as_of} -> {path}{' (overwrite,idempotent)' if existed else ''}")
        except Exception as e:
            rec = {"source": name, "status": "failed", "fetched_at": now(), "error": f"{type(e).__name__}: {e}"}
            results.append(rec)
            print(f"FAIL {name}: {rec['error']}")
    # run log (append-only manifest)
    DATA.mkdir(parents=True, exist_ok=True)
    with open(DATA / "run_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"run_at": now(), "results": results}, ensure_ascii=False) + "\n")
    ok = sum(1 for r in results if r["status"] == "ok")
    print(f"done {ok}/{len(results)} ok")
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
