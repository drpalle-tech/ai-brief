"""Render the AI brief site from data/*.json into docs/ (index.html + archive/)."""
import html, json, pathlib, sys
from datetime import date

ROOT = pathlib.Path(__file__).parent
DATA, SITE = ROOT / "data", ROOT / "docs"
IMPACT = {"Breaking": "#ff5d6c", "Deadline": "#ffb547", "Daily work": "#3ddc97", "Act soon": "#b18cff", "New model": "#6aa8ff", "Security": "#b18cff"}
e = lambda s: html.escape(str(s), quote=True)


def fmt(d):
    return date.fromisoformat(d).strftime("%d %b %Y")


def render(brief, days, prefix):
    d = brief["date"]
    major, fu, dl = brief.get("major", []), brief["followup"], brief.get("deadlines", [])
    brk, feats = brief.get("breaking", []), brief.get("features", [])
    brk_html = "".join(
        f'''<li><span class="vend">{e(b["vendor"])}</span><span class="when">{e(b["when"])}</span><b>{e(b["title"])}</b>
<div>{e(b["what"])} <span class="sw">→ {e(b["do"])}</span> <a href="{e(b["url"])}" target="_blank" rel="noopener">Source</a></div></li>''' for b in brk
    ) or '<li class="none">No breaking changes today.</li>'
    feat_html = "".join(
        f'''<article class="card feat" style="animation-delay:{.2 + i * .07:.2f}s">
<div class="top"><span class="fbadge {"ga" if f["status"] != "Preview" else ""}">{e(f["status"])}</span><span class="tool">{e(f["tool"])}</span></div>
<h3>{e(f["title"])}</h3><p>{e(f["what"])}</p><p class="sub small">Where: {e(f["where"])}</p>
<p class="do"><b>Try it for:</b> {e(f["try"])}</p><a href="{e(f["url"])}" target="_blank" rel="noopener">Source →</a></article>''' for i, f in enumerate(feats))
    cards = "".join(
        f'''<article class="card major" style="--c:{IMPACT.get(m["impact"], "#6aa8ff")};animation-delay:{.15 + i * .08:.2f}s">
<div class="top"><span class="badge">{e(m["impact"])}</span>{"".join(f'<span class="tool">{e(t)}</span>' for t in m.get("tools", []))}</div>
<h3>{e(m["title"])}</h3><p>{e(m["what"])}</p><p class="do"><b>Do this:</b> {e(m["do"])}</p>
<a href="{e(m["url"])}" target="_blank" rel="noopener">Source →</a></article>''' for i, m in enumerate(major))
    cats = sorted({f["cat"] for f in fu})
    fus = "".join(f'<li data-c="{e(f["cat"])}"><span class="cat">{e(f["cat"])}</span><a href="{e(f["url"])}" target="_blank" rel="noopener">{e(f["title"])}</a></li>' for f in fu)
    chips = "".join(f'<button class="chip" data-c="{e(c)}">{e(c)}</button>' for c in ["All"] + cats)
    arch = "".join(f'<a class="{"cur" if x == d else ""}" href="{prefix}archive/{x}.html">{fmt(x)}</a>' for x in days)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI Brief · {fmt(d)}</title><meta name="description" content="{e(brief["headline"])}">
<style>
:root{{--bg:#0b1020;--card:#131a2e;--ln:#26304d;--tx:#e6edf6;--mu:#93a1bd;--ac:#6aa8ff}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(1200px 600px at 10% -10%,#1b2650,transparent),var(--bg);color:var(--tx);font:15px/1.55 system-ui,Segoe UI,sans-serif}}
.wrap{{max-width:1040px;margin:auto;padding:28px 18px 60px}}a{{color:var(--ac)}}
header{{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:flex-end}}
h1{{margin:0;font-size:28px}}.sub{{color:var(--mu)}}h2{{font-size:17px;margin:28px 0 12px}}
.btn{{background:#1c2542;color:var(--tx);border:1px solid var(--ln);border-radius:8px;padding:7px 12px;cursor:pointer}}
.card{{background:var(--card);border:1px solid var(--ln);border-radius:14px;padding:16px;opacity:0;animation:up .6s ease forwards}}
@keyframes up{{from{{opacity:0;transform:translateY(14px)}}to{{opacity:1;transform:none}}}}
.glance{{display:grid;grid-template-columns:repeat(3,1fr) 2.4fr;gap:12px;margin-top:20px}}
.kpi .n{{font-size:30px;font-weight:700}}.kpi .l{{color:var(--mu);font-size:13px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(310px,1fr));gap:14px}}
.major{{border-top:3px solid var(--c)}}.major h3{{margin:8px 0;font-size:16px}}.major p{{margin:6px 0}}
.do{{background:#0e1428;border-radius:8px;padding:8px}}
.badge{{background:var(--c);color:#0b1020;font-weight:700;font-size:12px;padding:2px 8px;border-radius:99px;margin-right:6px}}
.tool{{border:1px solid var(--ln);color:var(--mu);font-size:12px;padding:1px 7px;border-radius:99px;margin-right:4px}}
details{{background:var(--card);border:1px solid var(--ln);border-radius:14px;padding:12px 16px;margin-top:28px}}
summary{{cursor:pointer;font-weight:700;font-size:17px}}ul{{list-style:none;padding:0;margin:12px 0 0}}
li{{padding:7px 0;border-bottom:1px solid var(--ln)}}.cat{{display:inline-block;width:78px;color:var(--mu);font-size:12px}}
.chip{{background:none;border:1px solid var(--ln);color:var(--mu);border-radius:99px;padding:3px 10px;margin:10px 6px 0 0;cursor:pointer}}.chip.on{{color:var(--tx);border-color:var(--ac)}}
.arch a{{display:inline-block;margin:4px 8px 4px 0;padding:4px 10px;border:1px solid var(--ln);border-radius:8px;text-decoration:none}}.arch a.cur{{border-color:var(--ac)}}
svg text{{fill:var(--mu);font-size:11px}}.dot{{cursor:pointer;transition:r .3s}}.dot:hover{{r:9}}
#tip{{position:fixed;pointer-events:none;background:#000c;padding:6px 9px;border-radius:6px;font-size:12px;opacity:0;max-width:260px}}
footer{{margin-top:30px;color:var(--mu);font-size:12px}}
.brk{{border:1px solid #ff5d6c66;border-left:4px solid #ff5d6c;margin-top:20px}}.brk h2{{margin:0 0 4px;color:#ff8a95}}
.brk li{{padding:9px 0}}.brk li div{{color:var(--mu);margin-top:3px}}.brk .none{{color:var(--mu)}}
.vend{{background:#ff5d6c22;color:#ff8a95;font-size:12px;padding:1px 8px;border-radius:99px;margin-right:6px}}.when{{color:#ffb547;font-size:12px;margin-right:8px}}.sw{{color:var(--tx)}}
.pulse{{display:inline-block;width:9px;height:9px;border-radius:50%;background:#ff5d6c;margin-right:8px;animation:pl 1.6s infinite}}@keyframes pl{{0%{{box-shadow:0 0 0 0 #ff5d6c99}}100%{{box-shadow:0 0 0 12px #ff5d6c00}}}}
.feats{{border:1px solid #3ddc9755;border-radius:16px;padding:16px;margin-top:22px;background:linear-gradient(180deg,#3ddc970d,transparent)}}.feats h2{{margin:0 0 12px;color:#7ff0c0}}
.feat{{border-top:3px solid #3ddc97}}.feat h3{{margin:8px 0;font-size:16px}}.feat p{{margin:6px 0}}.small{{font-size:13px}}
.fbadge{{background:#ffb547;color:#0b1020;font-weight:700;font-size:12px;padding:2px 8px;border-radius:99px;margin-right:6px}}.fbadge.ga{{background:#3ddc97}}
@media(max-width:760px){{.glance{{grid-template-columns:repeat(3,1fr)}}.tl{{grid-column:1/-1}}}}
@media print{{.card{{opacity:1;animation:none}}details{{display:block}}.btn{{display:none}}}}
</style></head><body><div class="wrap">
<header><div><div class="sub">AI Brief for engineers · {fmt(d)}</div><h1>{e(brief["headline"])}</h1></div>
<button class="btn" id="share">Copy link</button></header>
<section class="card brk" style="animation-delay:0s"><h2><span class="pulse"></span>Breaking changes ({len(brk)})</h2><ul>{brk_html}</ul></section>
<section class="feats"><h2>New for Copilot &amp; Claude: useful for dev and architecture</h2><div class="grid">{feat_html or '<p class="sub">Nothing new for Copilot or Claude today.</p>'}</div></section>
<section class="glance">
<div class="card kpi" style="animation-delay:.1s"><div class="n" data-n="{len(brk)}">0</div><div class="l">Breaking changes</div></div>
<div class="card kpi" style="animation-delay:.15s"><div class="n" data-n="{len(feats)}">0</div><div class="l">Copilot &amp; Claude features</div></div>
<div class="card kpi" style="animation-delay:.2s"><div class="n" data-n="{len(fu)}">0</div><div class="l">Follow up</div></div>
<div class="card tl" style="animation-delay:.25s"><div class="l sub" style="font-size:13px">Deadlines (hover a dot)</div><svg id="tl" width="100%" height="70"></svg></div>
</section>
{f'<h2>Other notable</h2><section class="grid">{cards}</section>' if major else ''}
<details><summary>Follow up ({len(fu)}): previews, research and admin news</summary><div id="chips">{chips}</div><ul id="fu">{fus}</ul></details>
<h2>Archive</h2><div class="arch">{arch}</div>
<footer>Every item is checked against its linked source. Vendor benchmark numbers are vendor claims. Generated with GitHub Copilot.</footer>
</div><div id="tip"></div>
<script>
const DL={json.dumps(dl)},TODAY="{d}";
document.querySelectorAll(".kpi .n").forEach(n=>{{let t=+n.dataset.n,i=0;const s=setInterval(()=>{{n.textContent=i;if(i++>=t)clearInterval(s)}},90)}});
(function(){{const s=document.getElementById("tl"),W=s.clientWidth||500,ns="http://www.w3.org/2000/svg",tip=document.getElementById("tip");
const ds=DL.map(x=>+new Date(x.d)).concat(+new Date(TODAY)),a=Math.min(...ds)-864e5*3,b=Math.max(...ds)+864e5*3,X=t=>14+(t-a)/(b-a)*(W-28);
const mk=(t,o)=>{{const e=document.createElementNS(ns,t);for(const k in o)e.setAttribute(k,o[k]);s.appendChild(e);return e}};
mk("line",{{x1:14,y1:30,x2:W-14,y2:30,stroke:"#26304d","stroke-width":2}});
const tx=X(+new Date(TODAY));mk("line",{{x1:tx,y1:12,x2:tx,y2:48,stroke:"#6aa8ff","stroke-dasharray":"3 3"}});mk("text",{{x:tx,y:62,"text-anchor":"middle"}}).textContent="Today";
DL.forEach((x,i)=>{{const t=+new Date(x.d),c=mk("circle",{{cx:X(t),cy:30,r:0,fill:t<+new Date(TODAY)?"#93a1bd":t==+new Date(TODAY)?"#ff5d6c":"#ffb547",class:"dot"}});
setTimeout(()=>c.setAttribute("r",6),300+i*150);
c.onmousemove=ev=>{{tip.innerHTML="<b>"+x.d+"</b><br>"+x.t;tip.style.left=ev.clientX+12+"px";tip.style.top=ev.clientY+12+"px";tip.style.opacity=1}};c.onmouseleave=()=>tip.style.opacity=0}})}})();
const chips=[...document.querySelectorAll(".chip")];chips[0].classList.add("on");
chips.forEach(c=>c.onclick=()=>{{chips.forEach(x=>x.classList.toggle("on",x===c));document.querySelectorAll("#fu li").forEach(li=>li.style.display=c.dataset.c==="All"||li.dataset.c===c.dataset.c?"":"none")}});
document.getElementById("share").onclick=function(){{navigator.clipboard.writeText(location.href).then(()=>this.textContent="Copied!")}};
</script></body></html>'''


def main():
    days = sorted((p.stem for p in DATA.glob("*.json")), reverse=True)
    if not days:
        sys.exit("no data")
    (SITE / "archive").mkdir(parents=True, exist_ok=True)
    for x in days:
        b = json.loads((DATA / f"{x}.json").read_text(encoding="utf-8"))
        (SITE / "archive" / f"{x}.html").write_text(render(b, days, "../"), encoding="utf-8")
    latest = json.loads((DATA / f"{days[0]}.json").read_text(encoding="utf-8"))
    (SITE / "index.html").write_text(render(latest, days, ""), encoding="utf-8")
    (SITE / ".nojekyll").write_text("")
    print(f"built {len(days)} day(s); latest {days[0]}")


if __name__ == "__main__":
    main()
