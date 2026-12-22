#!/usr/bin/env python3
"""Build the lecture agenda (docs/index.html) from data/.

    python build.py --check   # validate the data only
    python build.py           # validate, sort data/lectures.json, write docs/index.html

Needs Python 3.11+ and nothing else. See README.md for the data format.
"""
import datetime as dt
import html
import json
import os
import re
import sys
import tomllib

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, "data", "lectures.json")

# id -> label, in the order of the filter buttons
TOPICS = {
    "archaeology": "Archaeology & antiquity",
    "physics": "Physics",
    "astronomy": "Astronomy",
    "biology": "Biology",
    "chemistry": "Chemistry",
    "computing": "Maths & computing",
    "earth": "Earth & climate",
    "general": "General science",
    "history": "History",
    "medicine": "Medicine & health",
    "society": "Society & behaviour",
    "technology": "Technology",
}
DEFAULT = ["archaeology", "physics", "astronomy"]
TYPES = {"lecture": "", "series": "Series", "debate": "Debate", "book": "Book talk",
         "stargazing": "Stargazing", "activity": "Activity"}
STATUS = {"confirmed": "", "tentative": "To be confirmed", "full": "Fully booked", "cancelled": "Cancelled"}
FIELDS = ["id", "source", "type", "title", "speaker", "start", "end", "sessions", "venue", "city", "topics", "language",
          "price", "registration", "status", "note", "url", "first_seen", "last_checked"]
ONLINE = ["source", "title", "speaker", "topics", "language", "url", "first_seen"]
HOVO_CHANNEL = "https://www.youtube.com/c/HOVOAmsterdamVrijeUniversiteit"
WHEN = re.compile(r"\d{4}-\d\d-\d\d(T\d\d:\d\d)?")


def is_when(s):
    if not isinstance(s, str) or not WHEN.fullmatch(s):
        return False
    try:
        dt.datetime.fromisoformat(s)
        return True
    except ValueError:
        return False


def check(data, sources):
    errors, ids, seen = [], set(), {}
    if not is_when(data.get("updated")):
        errors.append("'updated' must be a date")
    for i, l in enumerate(data["lectures"]):
        name = l.get("id") or f"lecture number {i + 1}"
        bad = lambda m: errors.append(f"{name}: {m}")
        missing, extra = set(FIELDS) - set(l), set(l) - set(FIELDS)
        if missing or extra:
            bad(f"missing fields {sorted(missing)}, unknown fields {sorted(extra)}")
            continue
        if l["id"] in ids:
            bad("id used twice")
        ids.add(l["id"])
        if l["source"] not in sources:
            bad(f"unknown source {l['source']}")
        if l["type"] not in TYPES:
            bad(f"unknown type {l['type']}")
        if l["status"] not in STATUS:
            bad(f"unknown status {l['status']}")
        if not l["topics"] or set(l["topics"]) - set(TOPICS):
            bad(f"bad topics {l['topics']}")
        if not is_when(l["start"]):
            bad(f"bad start {l['start']}")
        elif l["end"] is not None and (not is_when(l["end"]) or l["end"] < l["start"]):
            bad(f"bad end {l['end']}")
        s = l["sessions"]
        if (l["type"] == "series") != bool(s):
            bad("'sessions' must be filled for a series and null otherwise")
        elif s and (not all(is_when(x) for x in s) or s != sorted(s) or s[0] != l["start"]
                    or not l["end"] or l["end"][:10] != s[-1][:10]):
            bad("sessions must be dates in order, from start to end")
        for f in ("first_seen", "last_checked"):
            if not is_when(l[f]):
                bad(f"bad {f}")
        if not l["title"] or not l["city"]:
            bad("title and city are required")
        if not re.match(r"https?://", l["url"] or ""):
            bad("url must start with http(s)://")
        key = (str(l["start"])[:10], l["city"], re.sub(r"\W+", "", str(l["title"]).lower()))
        if key in seen:
            bad(f"looks the same as {seen[key]}")
        seen[key] = name
    urls = set()
    for o in data["online"]:
        name = f"online '{o.get('title')}'"
        if set(o) != set(ONLINE):
            errors.append(f"{name}: fields must be {ONLINE}")
            continue
        if o["source"] not in sources or not o["topics"] or set(o["topics"]) - set(TOPICS):
            errors.append(f"{name}: unknown source or topics")
        if not re.match(r"https?://", o["url"]) or o["url"] in urls:
            errors.append(f"{name}: bad or repeated url")
        urls.add(o["url"])
    return errors


def esc(s):
    return html.escape(str(s), quote=True)


def day(s):
    d = dt.date.fromisoformat(s[:10])
    return f"{d:%a} {d.day} {d:%b}"


CSS = """
:root{color-scheme:dark;--bg:#080a12;--fg:#f1eee8;--mut:#bdb9b2;--line:rgba(255,255,255,.2);--card:rgba(8,10,18,.55);--acc:#93c7ee;--warn:#ff9a9d}
html{background:var(--bg)}
/* fixed layer instead of background-attachment, which iPhones ignore */
body::before{content:'';position:fixed;top:0;left:0;right:0;height:100vh;height:100lvh;z-index:-1;
background:linear-gradient(rgba(8,10,18,.62),rgba(8,10,18,.62)),url(veil-nebula.jpg) center/cover no-repeat}
*{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;color:var(--fg);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:760px;margin:0 auto;padding:28px 18px 60px}
h1{font-size:1.6rem;margin:0 0 4px;letter-spacing:-.01em}
.sub{color:var(--mut);margin:0 0 18px}
.filters{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 10px}
button{font:inherit;font-size:.9rem;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:999px;padding:5px 14px;cursor:pointer}
button[aria-pressed]::before{content:'○ '}
button[aria-pressed=true]{background:var(--fg);color:#080a12;border-color:var(--fg)}
button[aria-pressed=true]::before{content:'✓ '}
.tools{align-items:center;margin-bottom:24px}
.tools button:not([aria-pressed]){border-color:transparent;background:none;text-decoration:underline;padding:5px 6px}
#count{color:var(--mut);font-size:.9rem;margin-left:auto}
h2{font-size:1.15rem;margin:30px 0 4px;padding-bottom:4px;border-bottom:1px solid var(--line)}
ul{list-style:none;margin:0;padding:0}
li{display:grid;grid-template-columns:5.8rem 1fr;gap:12px;padding:11px 0;border-bottom:1px dashed var(--line)}
li:last-child{border-bottom:0}
li.past,li.cancelled{opacity:.55}
li.cancelled .title{text-decoration:line-through}
.when b{display:block;white-space:nowrap}
.when,.meta,.note{font-size:.9rem;color:var(--mut)}
.when b{color:var(--fg);font-size:1rem}
.when{font-variant-numeric:tabular-nums}
.title{font-weight:600;overflow-wrap:anywhere}
a{color:inherit}
.topics{font-size:.82rem;color:var(--acc)}
.tag{display:inline-block;font-size:.72rem;font-weight:600;border:1px solid currentColor;border-radius:4px;padding:0 5px;margin-left:6px;color:var(--mut)}
.tag.s{color:var(--warn)}
.empty{color:var(--mut)}
footer{margin-top:40px;color:var(--mut);font-size:.85rem}
"""

JS = """
(function(){
  var KEY='lecture-topics', topics=Array.from(document.querySelectorAll('[data-topic]')), up=document.getElementById('upcoming'), ams=document.getElementById('ams');
  function set(b,on){b.setAttribute('aria-pressed',String(on))}
  function on(b){return b.getAttribute('aria-pressed')==='true'}
  try{var saved=JSON.parse(localStorage.getItem(KEY));
    if(Array.isArray(saved)) topics.forEach(function(b){set(b,saved.indexOf(b.dataset.topic)>=0)});}catch(e){}
  try{set(ams,localStorage.getItem('lecture-amsterdam')==='1')}catch(e){}
  function apply(){
    var now=new Date().toLocaleString('sv-SE',{timeZone:'Europe/Amsterdam'}).slice(0,16).replace(' ','T');
    var chosen=topics.filter(on).map(function(b){return b.dataset.topic}), n=0;
    document.querySelectorAll('li').forEach(function(li){
      var past=li.dataset.until<now;
      li.classList.toggle('past',past);
      li.hidden=(on(up)&&past)||(on(ams)&&li.dataset.city&&li.dataset.city!=='Amsterdam')||!li.dataset.topics.split(' ').some(function(t){return chosen.indexOf(t)>=0});
      if(!li.hidden&&li.dataset.until!=='9999') n++;
    });
    document.querySelectorAll('section').forEach(function(s){s.hidden=!s.querySelector('li:not([hidden])')});
    document.getElementById('count').textContent=n+(n===1?' event':' events');
    document.getElementById('empty').hidden=n>0;
  }
  function save(){try{localStorage.setItem(KEY,JSON.stringify(topics.filter(on).map(function(b){return b.dataset.topic})));localStorage.setItem('lecture-amsterdam',on(ams)?'1':'0')}catch(e){} apply()}
  topics.forEach(function(b){b.addEventListener('click',function(){set(b,!on(b));save()})});
  document.getElementById('all').addEventListener('click',function(){topics.forEach(function(b){set(b,true)});save()});
  document.getElementById('reset').addEventListener('click',function(){topics.forEach(function(b){set(b,b.dataset.default==='1')});set(ams,false);save()});
  ams.addEventListener('click',function(){set(ams,!on(ams));save()});
  up.addEventListener('click',function(){set(up,!on(up));apply()});
  apply(); setInterval(apply,60000);
})();
"""


def item(l, sources):
    start, end = l["start"], l["end"]
    timed = "T" in start
    if timed:
        time = start[11:] + (f"–{end[11:]}" if end and "T" in end and end[:10] == start[:10] else "")
        until = end if end and "T" in end else start[:10] + "T23:59"
    else:
        time = f"to {day(end)}" if end and end[:10] > start else "time: see site"
        until = (end or start)[:10] + "T23:59"
    tags = "".join(f"<span class='tag{c}'>{esc(t)}</span>" for t, c in
                   ((TYPES[l["type"]], ""), (STATUS[l["status"]], " s"),
                    ("English" if l["language"] == "en" else "", "")) if t)
    place = l["city"] if not l["venue"] else f"{l['venue']}, {l['city']}"
    meta = " · ".join(esc(x) for x in (l["speaker"], place, l["price"]) if x)
    dates = "Dates: " + ", ".join(day(s) for s in l["sessions"]) + "." if l["sessions"] else ""
    notes = [dates, f"Registration: {l['registration']}." if l["registration"] else "", l["note"] or ""]
    note = " ".join(x for x in notes if x)
    src = sources[l["source"]]["name"]
    return (f"<li class='{esc(l['status'])}' data-topics='{esc(' '.join(l['topics']))}' data-until='{until}' data-city='{esc(l['city'])}'>"
            f"<div class=when><b>{day(start)}</b>{esc(time)}</div><div>"
            f"<a class=title href='{esc(l['url'])}' rel=noopener>{esc(l['title'])}</a>{tags}"
            f"<div class=meta>{meta}</div>" + (f"<div class=note>{esc(note)}</div>" if note else "")
            + f"<div class=topics>{esc(' · '.join(TOPICS[t] for t in l['topics']))} <span class=note>via {esc(src)}</span></div>"
            f"</div></li>")


def online(items, sources):
    if not items:
        return ""
    rows = "\n".join(
        f"<li data-topics='{esc(' '.join(o['topics']))}' data-until='9999'><div class=when>Video</div><div>"
        f"<a class=title href='{esc(o['url'])}' rel=noopener>{esc(o['title'])}</a>"
        f"<div class=meta>{esc(o['speaker'] or '')}</div>"
        f"<div class=topics>{esc(' · '.join(TOPICS[t] for t in o['topics']))} "
        f"<span class=note>via {esc(sources[o['source']]['name'])}</span></div></div></li>" for o in items)
    return (f"<section><h2>Free online, any time</h2><ul>\n{rows}\n</ul>"
            f"<p class=note><a href='{HOVO_CHANNEL}' rel=noopener>More free short lectures on HOVO's YouTube channel</a></p></section>")


def page(data, sources):
    months = {}
    for l in data["lectures"]:
        months.setdefault(l["start"][:7], []).append(l)
    body = "\n".join(f"<section><h2>{dt.date.fromisoformat(m + '-01'):%B %Y}</h2><ul>\n"
                     + "\n".join(item(l, sources) for l in ls) + "\n</ul></section>" for m, ls in months.items())
    body += "\n" + online(data["online"], sources)
    buttons = "".join(f"<button data-topic={t} data-default={int(t in DEFAULT)} "
                      f"aria-pressed={str(t in DEFAULT).lower()}>{esc(n)}</button>" for t, n in TOPICS.items())
    src = ", ".join(f"<a href='{esc(s['url'])}' rel=noopener>{esc(s['name'])}</a>" for s in sources.values() if s["active"])
    u = dt.date.fromisoformat(data["updated"])
    return f"""<!DOCTYPE html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content='width=device-width,initial-scale=1'>
<title>Science lectures and events</title><meta name=theme-color content='#080a12'><meta name=description content='Public science lectures in and around Amsterdam, Utrecht, Leiden and The Hague'>
<style>{CSS}</style></head><body><main>
<h1>Science lectures and events</h1>
<p class=sub>In and around Amsterdam, Utrecht, Leiden and The Hague · updated {u:%a} {u.day} {u:%b %Y}</p>
<nav class=filters aria-label='Filter by subject'>{buttons}</nav>
<div class='filters tools'><button id=upcoming aria-pressed=true>Upcoming only</button><button id=ams aria-pressed=false>Amsterdam only</button><button id=all>Select all</button><button id=reset>Reset</button><span id=count aria-live=polite></span></div>
<p id=empty class=empty hidden>Nothing to show. Select more subjects or switch off a filter.</p>
{body}
<footer>Updated every Sunday. Check the organiser's page before you go.<br>Sources: {src}<br>Background: Veil Nebula by Hubble. NASA, ESA, and the Hubble Heritage (STScI/AURA)-ESA/Hubble Collaboration; J. Hester (Arizona State University)</footer>
</main><script>{JS}</script></body></html>
"""


def main():
    with open(os.path.join(ROOT, "data", "sources.toml"), "rb") as f:
        sources = tomllib.load(f)
    with open(DATA, encoding="utf-8") as f:
        data = json.load(f)
    errors = check(data, sources)
    if errors:
        sys.exit("\n".join(errors))
    print(f"OK: {len(data['online'])} online, {len(data['lectures'])} lectures, {len(sources)} sources")
    if "--check" in sys.argv:
        return
    data["lectures"].sort(key=lambda l: (l["start"], l["id"]))
    data["lectures"] = [{k: l[k] for k in FIELDS} for l in data["lectures"]]
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")
    with open(os.path.join(ROOT, "docs", "index.html"), "w", encoding="utf-8") as f:
        f.write(page(data, sources))


if __name__ == "__main__":
    main()
