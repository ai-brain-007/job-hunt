#!/usr/bin/env python3
"""Find new Indeed jobs through Apify and prepare rows for the job_bulk tab.

No secrets here: the Apify token is injected by the environment's network proxy.

  fetch   run the scraper once for all keywords, keep only jobs never seen before,
          save them in --out and print a short list to judge them
  shape   write ready-to-paste JSON files (values + formulas) into --out; jobs passed
          with --full keep their whole description, the others a short extract
  commit  remember the jobs from the last fetch as "seen" (run after the sheet write worked)
  seed    add ids (one per line in a file) to the "seen" list
"""
import argparse, datetime, json, os, sys, time, urllib.parse, urllib.request

API = "https://api.apify.com/v2"
ACTOR = "MXLpngmVpE8WTESQr"          # borderline/indeed-scraper (same one the old n8n flow used)
STORE = "job-hunt-state"
URL_TMPL = ("https://uk.indeed.com/jobs?q={q}&c=United+Kingdom&l=Remote"
            "&sc=0kf%3Aattr%28DSQF7%29%3B&fromage=1&sort=date")
MAX_DESC = 12000
SHORT_DESC = 600
CHUNK_ROWS, CHUNK_CHARS = 12, 30000

F_ROWID = '=IF(INDIRECT("B" & ROW())<>"", ROW(), "")'
F_STATUS = ('=IF(INDIRECT("D"&ROW())="", "", IF(NOW() - (DATEVALUE(MID(INDIRECT("D"&ROW()), 1, 10)) + '
            'TIMEVALUE(MID(INDIRECT("D"&ROW()), 12, 8))) >= 30, "OBSELETE", IF(INDIRECT("AA"&ROW())=0, '
            '"NOT SELECTED", IF(INDIRECT("AA"&ROW())=10, "SELECTED", "TBC"))))')
F_KEY = '=IF(INDIRECT("F" & ROW()) <> "", INDIRECT("F" & ROW()), "")'
F_CAT = ('=IF(INDIRECT("V" & ROW())<>"", INDEX(SPLIT(SUBSTITUTE(INDIRECT("V" & ROW()), '
         '"https://uk.indeed.com/jobs?q=", ""), "&"), 1), "")')
F_KW = ('=IF(SUMPRODUCT(N(ARRAYFORMULA(REGEXMATCH(LOWER(" "&INDIRECT("job_bulk!{col}" & ROW())&" "), '
        '"\\b"&ARRAYFORMULA(REGEXREPLACE(LOWER(FILTER({tab}!$A$2:A, {tab}!$A$2:A<>"")), '
        '"([.^$|()*+?{{}}\\[\\]\\\\])","\\\\$1"))&"\\b"))))>0, "HAS ({s}) KW", "HAS NO ({s}) KW")')
F_NEG = F_KW.format(col="G", tab="neg_kw", s="-")
F_POS = F_KW.format(col="N", tab="pos_kw", s="+")
F_CONF = ('=IF(AND(INDIRECT("Y"&ROW())="HAS (-) KW", INDIRECT("Z"&ROW())="HAS NO (+) KW"), 0,'
          'IF(AND(INDIRECT("Z"&ROW())="HAS (+) KW", INDIRECT("Y"&ROW())="HAS NO (-) KW"), 10,5))')


def call(method, path, body=None, raw=False):
    data = None
    headers = {}
    if body is not None:
        data = json.dumps(body).encode()
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(API + path, data=data, method=method, headers=headers)
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                txt = r.read().decode()
                return txt if raw else (json.loads(txt) if txt else None)
        except urllib.error.HTTPError as e:
            if e.code == 404 and method == "GET":
                return None
            if e.code < 500 or attempt == 3:
                sys.exit(f"Apify error {e.code} on {method} {path}: {e.read().decode()[:300]}")
        except Exception as e:  # network hiccup
            if attempt == 3:
                sys.exit(f"Network error on {method} {path}: {e}")
        time.sleep(3 * (attempt + 1))


def store_id():
    return call("POST", f"/key-value-stores?name={STORE}")["data"]["id"]


def load_seen():
    rec = call("GET", f"/key-value-stores/{store_id()}/records/seen_ids")
    return rec if isinstance(rec, dict) else {}


def save_seen(seen):
    cutoff = (datetime.date.today() - datetime.timedelta(days=60)).isoformat()
    seen = {k: v for k, v in seen.items() if v >= cutoff}
    call("PUT", f"/key-value-stores/{store_id()}/records/seen_ids", seen)
    return len(seen)


def j(v):
    return json.dumps(v, ensure_ascii=False, separators=(",", ":"))


def desc(x, full):
    d = x.get("descriptionText") or ""
    if full or len(d) <= SHORT_DESC:
        return d[:MAX_DESC]
    return d[:SHORT_DESC] + " [...shortened: not a match]"


def to_row(x, now, full=True):
    rating = x.get("rating") or {}
    loc = x.get("location") or {}
    return [
        now,                                              # D last_modified
        None,                                             # E category (formula, written separately)
        x.get("jobKey", ""),                              # F id
        x.get("title", ""),                               # G positionName
        x.get("companyName") or x.get("sourceEmployerName") or "",  # H company
        x.get("jobUrl", ""),                              # I url
        x.get("applyUrl", ""),                            # J externalApplyLink
        loc.get("city") or loc.get("formattedAddressShort") or "",  # K location
        j(x.get("jobType") or []),                        # L jobType
        j(x.get("salary") or {}),                         # M salary
        desc(x, full),                                    # N description
        "",                                               # O descriptionHTML (not needed any more)
        bool(x.get("expired")),                           # P isExpire
        x.get("datePublished", ""),                       # Q postedAt
        j(x.get("scrapedAt", now)),                       # R scrapedAt
        x.get("datePublished", ""),                       # S postingDateParsed
        j(rating),                                        # T rating
        rating.get("rating", ""),                         # U reviewsCount
        (x.get("scrapingInfo") or {}).get("inputUrl", ""),  # V urlInput
        "",                                               # W searchInput (old raw dump, dropped)
    ]


def fetch(a):
    os.makedirs(a.out, exist_ok=True)
    for f in os.listdir(a.out):
        os.remove(os.path.join(a.out, f))
    urls = [URL_TMPL.format(q=urllib.parse.quote_plus(q)) for q in a.q] + list(a.url)
    if a.dataset:
        ds, cost, secs = a.dataset, None, None
    else:
        if not urls:
            sys.exit("No keywords given.")
        run = call("POST", f"/acts/{ACTOR}/runs", {
            "country": "uk", "location": "United Kingdom", "remote": "remote", "sort": "relevance",
            "urls": urls, "maxRowsPerUrl": 1000, "enableUniqueJobs": True, "includeSimilarJobs": True,
        })["data"]
        for _ in range(40):
            run = call("GET", f"/actor-runs/{run['id']}?waitForFinish=30")["data"]
            if run["status"] not in ("READY", "RUNNING"):
                break
        if run["status"] != "SUCCEEDED":
            sys.exit(f"Apify run {run['id']} ended with status {run['status']}")
        ds, cost = run["defaultDatasetId"], run.get("usageTotalUsd")
        secs = (run.get("stats") or {}).get("runTimeSecs")
    items = call("GET", f"/datasets/{ds}/items?clean=1") or []
    seen = load_seen()
    exclude = set()
    if a.exclude and os.path.exists(a.exclude):
        exclude = {l.strip() for l in open(a.exclude) if l.strip()}
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    new, ids = [], set()
    for x in items:
        k = x.get("jobKey")
        if not k or k in seen or k in exclude or k in ids:
            continue
        ids.add(k)
        new.append(x)
    json.dump({"now": now, "items": new}, open(os.path.join(a.out, "new_items.json"), "w"), ensure_ascii=False)
    print(f"scraped={len(items)} new={len(new)} apify_cost_usd={cost} run_seconds={secs}")
    for i, x in enumerate(new):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(
            (x.get("scrapingInfo") or {}).get("inputUrl", "")).query).get("q", [""])[0]
        sal = (x.get("salary") or {}).get("salaryText", "")
        snippet = " ".join((x.get("descriptionText") or "").split())[:a.snippet]
        print(f"--- {i+1} | id={x['jobKey']} | posted={x.get('datePublished','')} | keyword={q}\n"
              f"title: {x.get('title','')}\ncompany: {x.get('companyName') or x.get('sourceEmployerName') or ''}"
              f" | salary: {sal} | type: {', '.join(x.get('jobType') or [])}\n"
              f"skills: {', '.join((x.get('attributes') or [])[:25])}\nextract: {snippet}")


def shape(a):
    d = json.load(open(os.path.join(a.out, "new_items.json")))
    new, now, full = d["items"], d["now"], set(a.full)
    rows = [to_row(x, now, x["jobKey"] in full) for x in new]
    for f in os.listdir(a.out):
        if f.startswith(("values_", "formulas_")):
            os.remove(os.path.join(a.out, f))
    chunks, cur, size = [], [], 0
    for r in rows:
        n = len(j(r))
        if cur and (len(cur) >= CHUNK_ROWS or size + n > CHUNK_CHARS):
            chunks.append(cur); cur, size = [], 0
        cur.append(r); size += n
    if cur:
        chunks.append(cur)
    for i, c in enumerate(chunks, 1):
        json.dump(c, open(os.path.join(a.out, f"values_{i:02d}.json"), "w"), ensure_ascii=False)
    n = len(rows)
    json.dump([[F_ROWID, F_KEY, F_STATUS]] * n, open(os.path.join(a.out, "formulas_A_C.json"), "w"))
    json.dump([[F_CAT]] * n, open(os.path.join(a.out, "formulas_E.json"), "w"))
    json.dump([[F_NEG, F_POS, F_CONF]] * n, open(os.path.join(a.out, "formulas_Y_AA.json"), "w"))
    json.dump({"ids": [x["jobKey"] for x in new], "date": now[:10]},
              open(os.path.join(a.out, "pending.json"), "w"))
    print(f"rows={n} full={sum(x['jobKey'] in full for x in new)} files:")
    for i, c in enumerate(chunks, 1):
        print(f"  values_{i:02d}.json  rows={len(c)}  ids={[r[2] for r in c]}")


def commit(a):
    p = json.load(open(os.path.join(a.out, "pending.json")))
    seen = load_seen()
    for k in p["ids"]:
        seen[k] = p["date"]
    print("seen list now holds", save_seen(seen), "job ids")


def seed(a):
    seen = load_seen()
    today = datetime.date.today().isoformat()
    for l in open(a.ids):
        if l.strip():
            seen.setdefault(l.strip(), today)
    print("seen list now holds", save_seen(seen), "job ids")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("--q", nargs="*", default=[], help="keywords, e.g. admin 'supply chain'")
    f.add_argument("--url", nargs="*", default=[], help="extra full Indeed search links")
    f.add_argument("--out", default="/tmp/find_jobs")
    f.add_argument("--exclude", help="file with job ids already in the sheet, one per line")
    f.add_argument("--dataset", help="reuse an existing Apify dataset instead of running (testing)")
    f.add_argument("--snippet", type=int, default=500)
    h = sub.add_parser("shape"); h.add_argument("--out", default="/tmp/find_jobs")
    h.add_argument("--full", nargs="*", default=[], help="job ids that keep their whole description")
    c = sub.add_parser("commit"); c.add_argument("--out", default="/tmp/find_jobs")
    s = sub.add_parser("seed"); s.add_argument("--ids", required=True)
    a = ap.parse_args()
    {"fetch": fetch, "shape": shape, "commit": commit, "seed": seed}[a.cmd](a)
