"""Build the "New jobs to review" page for the latest find-jobs batch.

Reads the rows that `find_jobs.py shape` wrote to /tmp/find_jobs/values_*.json and a JSON
list of ai_reason strings (same order, each starting with SELECTED, TBC or NOT SELECTED),
and writes one index.html: a table with a status drop-down per job and a Submit button.
Submit sends the choices to Claude as a comment on the page; if that is not available it
shows the same text to copy into the chat.

    python3 scripts/review_page.py --start-row 49 --reasons reasons.json --out DIR

With --jobs FILE it builds the page from rows read back from the sheet instead (every job
still waiting for review, over several runs).
"""
import argparse, glob, html, json, os

STATUSES = ["NOT SELECTED", "SELECTED", "TBC"]

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>New jobs to review</title>
<meta name="claude:search" content="A review table of newly found job adverts. Each row shows the job title, company, pay and a one-line reason, with a drop-down to mark it selected, not selected or to be confirmed. A Submit button sends the choices to Claude.">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600&family=IBM+Plex+Sans:wght@400;500;600&display=swap">
<style>
:root{
  /* layout: one header strip with the counts, one dense review table, a sticky submit bar */
  --bg:#f4f6f3; --panel:#ffffff; --ink:#1c2420; --muted:#5d6a63; --line:#d7ddd8;
  --accent:#0f6b54; --accent-ink:#ffffff;
  --yes:#0f6b54; --yes-bg:#dff1ea; --maybe:#8a5a00; --maybe-bg:#fbeccb; --no:#5d6a63; --no-bg:#e9ecea;
  --display:"Fraunces",Georgia,serif; --body:"IBM Plex Sans",system-ui,-apple-system,"Segoe UI",sans-serif;
}
@media (prefers-color-scheme: dark){
  :root:not([data-theme="light"]){
    color-scheme:dark;
    --bg:#121815; --panel:#1a221e; --ink:#e7ede9; --muted:#9aa8a0; --line:#2c3832;
    --accent:#4fc3a1; --accent-ink:#0c1512;
    --yes:#6fd6b6; --yes-bg:#15382d; --maybe:#f0c060; --maybe-bg:#3b2d0c; --no:#9aa8a0; --no-bg:#242d28;
  }
}
:root[data-theme="dark"]{
  color-scheme:dark;
  --bg:#121815; --panel:#1a221e; --ink:#e7ede9; --muted:#9aa8a0; --line:#2c3832;
  --accent:#4fc3a1; --accent-ink:#0c1512;
  --yes:#6fd6b6; --yes-bg:#15382d; --maybe:#f0c060; --maybe-bg:#3b2d0c; --no:#9aa8a0; --no-bg:#242d28;
}
*{box-sizing:border-box}
html,body{margin:0}
body{background:var(--bg);color:var(--ink);font-family:var(--body);font-size:15px;line-height:1.45;padding:24px 16px 96px}
main{max-width:1080px;margin:0 auto;display:flex;flex-direction:column;gap:16px}
h1{font-family:var(--display);font-weight:600;font-size:28px;margin:0;text-wrap:balance}
.sub{color:var(--muted);margin:0}
.counts{display:flex;flex-wrap:wrap;gap:8px}
.chip{border-radius:999px;padding:4px 12px;font-weight:600;font-size:13px;font-variant-numeric:tabular-nums}
.chip.yes{background:var(--yes-bg);color:var(--yes)}
.chip.maybe{background:var(--maybe-bg);color:var(--maybe)}
.chip.no{background:var(--no-bg);color:var(--no)}
.wrap{background:var(--panel);border:1px solid var(--line);border-radius:10px;overflow-x:auto}
table{border-collapse:collapse;width:100%;min-width:720px}
th,td{text-align:left;padding:10px 12px;border-bottom:1px solid var(--line);vertical-align:top}
th{font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:var(--muted);font-weight:600}
tr:last-child td{border-bottom:0}
td.row{color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
td.title a{color:var(--ink);font-weight:600;text-decoration:underline;text-decoration-color:var(--line);text-underline-offset:3px}
td.title a:hover{text-decoration-color:var(--accent)}
td.pay{white-space:nowrap;font-variant-numeric:tabular-nums}
td.why{color:var(--muted);min-width:240px}
tr.s-yes td.row{box-shadow:inset 4px 0 0 var(--yes)}
tr.s-maybe td.row{box-shadow:inset 4px 0 0 var(--maybe)}
select{font:inherit;font-weight:600;padding:6px 8px;border-radius:8px;border:1px solid var(--line);background:var(--no-bg);color:var(--no);min-width:150px}
select.yes{background:var(--yes-bg);color:var(--yes);border-color:var(--yes)}
select.maybe{background:var(--maybe-bg);color:var(--maybe);border-color:var(--maybe)}
select:focus-visible,button:focus-visible,a:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
.bar{position:fixed;left:0;right:0;bottom:0;background:var(--panel);border-top:1px solid var(--line);padding:12px 16px}
.bar div{max-width:1080px;margin:0 auto;display:flex;flex-wrap:wrap;gap:12px;align-items:center}
button{font:inherit;font-weight:600;border:0;border-radius:8px;padding:10px 18px;background:var(--accent);color:var(--accent-ink);cursor:pointer}
button[disabled]{opacity:.55;cursor:default}
#msg{color:var(--muted);flex:1;min-width:200px}
#fallback{display:none;flex-direction:column;gap:8px;background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px}
#fallback textarea{font:13px/1.4 ui-monospace,Menlo,Consolas,monospace;width:100%;min-height:120px;border:1px solid var(--line);border-radius:8px;padding:8px;background:var(--bg);color:var(--ink)}
@media (max-width:700px){
  .wrap{overflow-x:visible}
  table{min-width:0;display:block}
  thead{display:none}
  tbody{display:block}
  tr{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:4px 12px;padding:12px;border-bottom:1px solid var(--line)}
  tr:last-child{border-bottom:0}
  td{padding:0;border:0;min-width:0}
  td.row{grid-column:1 / -1;font-size:12px}
  td.row::before{content:"Row "}
  td.title{grid-column:1;align-self:center}
  td.pick{grid-column:2;align-self:center}
  td.co{grid-column:1;font-weight:500}
  td.pay{grid-column:2;text-align:right;color:var(--muted)}
  td.why{grid-column:1 / -1;min-width:0}
  tr.s-yes td.row,tr.s-maybe td.row{box-shadow:none}
  tr.s-yes{box-shadow:inset 4px 0 0 var(--yes)}
  tr.s-maybe{box-shadow:inset 4px 0 0 var(--maybe)}
  select{min-width:0}
}
</style>
</head>
<body>
<main>
  <header>
    <h1>New jobs to review</h1>
    <p class="sub" id="sub"></p>
  </header>
  <div class="counts" id="counts"></div>
  <div class="wrap">
    <table>
      <thead><tr><th>Row</th><th>Job title</th><th>Your choice</th><th>Company</th><th>Pay</th><th>Claude's reason</th></tr></thead>
      <tbody id="rows"></tbody>
    </table>
  </div>
  <div id="fallback">
    <strong>Paste this into the chat with Claude</strong>
    <span class="sub">Sending from the page is not available here. Copy the text below and send it in the chat.</span>
    <textarea id="fallbackText" readonly></textarea>
    <span><button type="button" id="copy">Copy</button></span>
  </div>
</main>
<div class="bar"><div>
  <button type="button" id="submit">Submit and start step 2</button>
  <span id="msg">Change any status, then submit. Claude updates the sheet and migrates the SELECTED jobs.</span>
</div></div>
<script id="data" type="application/json">__DATA__</script>
<script>
const D = JSON.parse(document.getElementById('data').textContent);
const CLS = {'SELECTED':'yes','TBC':'maybe','NOT SELECTED':'no'};
const el = (t, c, txt) => { const e = document.createElement(t); if (c) e.className = c; if (txt != null) e.textContent = txt; return e; };
document.getElementById('sub').textContent = D.jobs.length + ' jobs waiting for your review (' + D.batch + ').';
const body = document.getElementById('rows');
function paint(tr, sel){ sel.className = CLS[sel.value]; tr.className = 's-' + CLS[sel.value]; }
function counts(){
  const c = {'SELECTED':0,'TBC':0,'NOT SELECTED':0};
  document.querySelectorAll('select').forEach(s => c[s.value]++);
  const box = document.getElementById('counts'); box.textContent = '';
  for (const k of ['SELECTED','TBC','NOT SELECTED']) box.appendChild(el('span','chip ' + CLS[k], c[k] + ' ' + k));
}
for (const j of D.jobs){
  const tr = el('tr');
  tr.appendChild(el('td','row', String(j.row)));
  const t = el('td','title');
  if (/^https:\/\//.test(j.link)) { const a = el('a', null, j.title); a.href = j.link; a.target = '_blank'; a.rel = 'noopener'; t.appendChild(a); }
  else t.textContent = j.title;
  tr.appendChild(t);
  const td = el('td'); const sel = el('select'); sel.id = 'st-' + j.id; sel.setAttribute('aria-label', 'Status for ' + j.title);
  for (const s of D.statuses){ const o = el('option', null, s); o.value = s; if (s === j.status) o.selected = true; sel.appendChild(o); }
  sel.addEventListener('change', () => { paint(tr, sel); counts(); });
  td.className = 'pick'; td.appendChild(sel); tr.appendChild(td);
  tr.appendChild(el('td','co', j.company));
  tr.appendChild(el('td','pay', j.pay || 'not stated'));
  tr.appendChild(el('td','why', j.reason));
  body.appendChild(tr); paint(tr, sel);
}
counts();
function text(){
  const lines = ['JOB REVIEW ' + D.batch];
  for (const j of D.jobs) lines.push(j.row + ' ' + j.id + ' ' + document.getElementById('st-' + j.id).value);
  lines.push('Update the sheet with these statuses, then begin step 2.');
  return lines.join('\n');
}
const msg = document.getElementById('msg'), btn = document.getElementById('submit');
function fallback(why){
  document.getElementById('fallbackText').value = text();
  document.getElementById('fallback').style.display = 'flex';
  msg.textContent = why + ' Copy the text shown above the bar and send it in the chat.';
  document.getElementById('fallback').scrollIntoView({block:'center'});
}
document.getElementById('copy').addEventListener('click', async () => {
  try { await navigator.clipboard.writeText(document.getElementById('fallbackText').value); msg.textContent = 'Copied. Paste it into the chat with Claude.'; }
  catch (e) { document.getElementById('fallbackText').select(); msg.textContent = 'Select the text and copy it by hand.'; }
});
btn.addEventListener('click', async () => {
  btn.disabled = true; msg.textContent = 'Sending your choices to Claude...';
  try {
    const c = window.claude && window.claude.use ? await Promise.race([window.claude.use('comments'), new Promise(r => setTimeout(() => r(null), 8000))]) : null;
    if (!c || (await c.canSendToClaude()) !== 'available') { btn.disabled = false; return fallback('Sending from the page is not available right now.'); }
    const anchor = await c.anchorFor(btn);
    await c.sendToClaude({anchor, text: text()});
    msg.textContent = 'Sent. Claude is updating the sheet and starting step 2. The result appears in the chat.';
  } catch (e) {
    btn.disabled = false;
    fallback('Your choices were not sent (' + ((e && e.code) || 'error') + ').');
  }
});
</script>
<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>
</body>
</html>
"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--jobs", help="JSON list of jobs read from the sheet: row, id, title, company, "
                                  "link, pay (the salary cell or its text), status, reason")
    p.add_argument("--start-row", type=int)
    p.add_argument("--reasons")
    p.add_argument("--src", default="/tmp/find_jobs")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    jobs = []
    if a.jobs:
        for j in json.load(open(a.jobs)):
            if j["status"] not in STATUSES:
                continue  # already migrated or obsolete: nothing to review
            pay = j.get("pay") or ""
            if pay.strip().startswith("{"):
                try:
                    pay = (json.loads(pay) or {}).get("salaryText", "")
                except ValueError:
                    pay = ""
            why = j.get("reason") or ""
            for s in ("NOT SELECTED", "SELECTED", "TBC"):
                if why.startswith(s):
                    why = why[len(s):].lstrip(" -")
                    break
            jobs.append({"row": j["row"], "id": j["id"], "title": j["title"], "company": j["company"],
                         "link": j.get("link", ""), "pay": pay, "status": j["status"], "reason": why})
        label = f"rows {jobs[0]['row']} to {jobs[-1]['row']}"
    else:
        rows = []
        for f in sorted(glob.glob(os.path.join(a.src, "values_*.json"))):
            rows += json.load(open(f))
        reasons = json.load(open(a.reasons))
        if len(rows) != len(reasons):
            raise SystemExit(f"{len(rows)} jobs but {len(reasons)} reasons")
        for i, (r, why) in enumerate(zip(rows, reasons)):
            status = next((s for s in ("NOT SELECTED", "SELECTED", "TBC") if why.startswith(s)), None)
            if not status:
                raise SystemExit(f"reason {i + 1} does not start with a status")
            try:
                pay = (json.loads(r[9]) or {}).get("salaryText", "")
            except (TypeError, ValueError):
                pay = ""
            jobs.append({"row": a.start_row + i, "id": r[2], "title": r[3], "company": r[4], "link": r[5],
                         "pay": pay, "status": status, "reason": why[len(status):].lstrip(" -")})
        label = rows[0][0][:16].replace("T", " ") + " UTC"
    data = json.dumps({"batch": label, "statuses": STATUSES, "jobs": jobs},
                      ensure_ascii=False).replace("<", "\\u003c")
    os.makedirs(a.out, exist_ok=True)
    out = os.path.join(a.out, "index.html")
    open(out, "w").write(PAGE.replace("__DATA__", data))
    print(f"{out}: {len(jobs)} jobs, rows {jobs[0]['row']}-{jobs[-1]['row']}")


if __name__ == "__main__":
    main()
