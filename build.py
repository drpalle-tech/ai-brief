"""Render the AI brief site from data/*.json into docs/ (index.html + archive/)."""
import html, json, pathlib, sys
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).parent
DATA, SITE = ROOT / "data", ROOT / "docs"
IMPACT = {"Breaking": "#ff5d6c", "Deadline": "#ffb547", "Daily work": "#3ddc97", "Act soon": "#b18cff", "New model": "#6aa8ff", "Security": "#b18cff"}
e = lambda s: html.escape(str(s), quote=True)
SRC = lambda u: f'<a class="src" href="{e(u)}" target="_blank" rel="noopener" title="Source">↗ source</a>'


def fmt(d):
    return date.fromisoformat(d).strftime("%d %b %Y")


def more(text):
    return f'<details class="more"><summary>more</summary><p>{e(text)}</p></details>' if text else ""


def render(brief, days, prefix, week=False):
    d = brief["date"]
    brk, feats = brief.get("breaking", []), brief.get("features", [])
    major, fu, dl = brief.get("major", []), brief.get("followup", []), brief.get("deadlines", [])

    brk_html = "".join(
        f'''<li class="rv" data-k="{e(b["url"])}" style="--i:{i}"><div class="bh"><span class="vend">{e(b["vendor"])}</span><span class="when">⏱ {e(b["when"])}</span><b>{e(b["title"])}</b>{SRC(b["url"])}</div>
<div class="swaps">{"".join(f'<span class="swap" style="--j:{j}"><s>{e(o)}</s><i>→</i><span class="nw">{e(n)}</span></span>' for j, (o, n) in enumerate(b.get("swaps", [])))}</div>
<div class="act">👉 {e(b["do"])}</div>{more(b.get("what"))}</li>''' for i, b in enumerate(brk)
    ) or '<li class="none">✅ No breaking changes today.</li>'

    feat_html = "".join(
        f'''<div class="flip rv" data-k="{e(f["url"])}" style="--i:{i}" tabindex="0" role="button" aria-label="{e(f["title"])}: flip for details"><div class="in3d">
<div class="face front"><div class="ico">{e(f.get("icon", "✨"))}</div><span class="pill {"pv" if f["status"] == "Preview" else "ga"}">{e(f["status"])}</span><span class="tool">{e(f["tool"])}</span><h3>{e(f["title"])}</h3><div class="hint">hover / tap ↻</div></div>
<div class="face back"><b>Try it for</b><p>{e(f["try"])}</p><p class="where">📍 {e(f["where"])}</p>{SRC(f["url"])}</div></div></div>''' for i, f in enumerate(feats))

    notable = "".join(
        f'''<div class="card note rv" data-k="{e(m["url"])}" style="--i:{i};--c:{IMPACT.get(m["impact"], "#6aa8ff")}"><span class="ico sm">{e(m.get("icon", "•"))}</span><div><span class="badge">{e(m["impact"])}</span>
<b>{e(m["title"])}</b><div class="act">👉 {e(m["do"])}</div>{more(m.get("what"))}{SRC(m["url"])}</div></div>''' for i, m in enumerate(major))

    cats = sorted({f["cat"] for f in fu})
    up = sorted((x for x in dl if x["d"] > d), key=lambda x: x["d"])
    dl_list = "".join(f'<li><span class="when">in {(date.fromisoformat(x["d"]) - date.fromisoformat(d)).days}d · {fmt(x["d"])}</span> {e(x["t"])}</li>' for x in up)
    fus = "".join(f'<li data-k="{e(f["url"])}" data-c="{e(f["cat"])}"><span class="cat">{e(f["cat"])}</span><a href="{e(f["url"])}" target="_blank" rel="noopener">{e(f["title"])}</a></li>' for f in fu)
    chips = "".join(f'<button class="chip" data-c="{e(c)}">{e(c)}</button>' for c in ["All"] + cats)
    arch = "".join(f'<a class="{"cur" if x == d else ""}" href="{prefix}archive/{x}.html">{fmt(x)}</a>' for x in days)

    sec = lambda sid, title, body, cls="": f'<section id="{sid}" class="sec {cls}"><h2 class="rv">{title}</h2>{body}</section>'
    body = (
        sec("s-brk", '<span class="pulse"></span>Breaking changes', f'<ul class="brk">{brk_html}</ul>', "red")
        + sec("s-feat", "✨ New for Copilot &amp; Claude", f'<div class="flips">{feat_html or "<p class=sub>Nothing new for Copilot or Claude today.</p>"}</div>', "green")
        + sec("s-tl", "📅 Deadlines", '<div class="card rv"><svg id="tl" width="100%" height="110"></svg>' + (f'<ul class="dll">{dl_list}</ul>' if dl_list else '') + '</div>')
        + (sec("s-note", "👀 Other notable", f'<div class="notes">{notable}</div>') if major else "")
        + sec("s-fu", "", f'<details class="fu rv"><summary>📌 Follow up ({len(fu)}): previews, research, admin</summary><div id="chips">{chips}</div><ul id="fu">{fus}</ul></details>')
    )
    if week:
        d0 = (date.fromisoformat(d) - timedelta(days=6)).isoformat()
        title, subt = f"AI Brief · week to {fmt(d)}", f"This week in AI · {fmt(d0)} to {fmt(d)}"
        nav = f'<a class="btn" href="{prefix}index.html">📰 Today</a>'
    else:
        title, subt = f"AI Brief · {fmt(d)}", f"AI Brief for engineers · {fmt(d)}"
        nav = f'<a class="btn" href="{prefix}week.html">📅 This week</a>'
    return (TEMPLATE
            .replace("%TITLE%", title).replace("%SUBT%", subt).replace("%NAV%", nav).replace("%DESC%", e(brief["headline"]))
            .replace("%DATE%", fmt(d)).replace("%HEADLINE%", e(brief["headline"]))
            .replace("%NB%", str(len(brk))).replace("%NF%", str(len(feats)))
            .replace("%BODY%", body).replace("%ARCH%", arch)
            .replace("%DL%", json.dumps(dl)).replace("%TODAY%", d))


TEMPLATE = r'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>%TITLE%</title><meta name="description" content="%DESC%">
<style>
:root{--bg:#0b1020;--card:#131a2e;--ln:#26304d;--tx:#e6edf6;--mu:#93a1bd;--ac:#6aa8ff;--rd:#ff5d6c;--gr:#3ddc97;--am:#ffb547}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--tx);font:15px/1.5 system-ui,Segoe UI,sans-serif;overflow-x:hidden}
body:before{content:"";position:fixed;inset:-20%;z-index:-1;background:radial-gradient(600px 400px at 15% 10%,#1b2a6066,transparent),radial-gradient(500px 400px at 85% 30%,#3ddc9718,transparent),radial-gradient(500px 400px at 50% 90%,#ff5d6c14,transparent);animation:drift 24s ease-in-out infinite alternate}
@keyframes drift{to{transform:translate(4%,-3%) rotate(3deg)}}
#prog{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--rd),var(--am),var(--gr));z-index:9}
.wrap{max-width:1060px;margin:auto;padding:26px 18px 70px}a{color:var(--ac)}
header{display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;align-items:flex-end}
h1{margin:4px 0 0;font-size:clamp(20px,3vw,28px);background:linear-gradient(90deg,#fff,#9fc3ff);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:var(--mu)}h2{font-size:19px;margin:0 0 14px}.btns{display:flex;gap:8px}
.btn{background:#1c2542;color:var(--tx);border:1px solid var(--ln);border-radius:10px;padding:8px 14px;cursor:pointer;font-weight:600;transition:.2s}.btn:hover{border-color:var(--ac);transform:translateY(-1px)}
.btn.play{background:linear-gradient(90deg,#3ddc97,#6aa8ff);color:#0b1020;border:0}
.card{background:var(--card);border:1px solid var(--ln);border-radius:14px;padding:16px}
.sec{margin-top:34px;border-radius:18px;transition:box-shadow .4s}.sec.now{box-shadow:0 0 0 2px var(--ac),0 0 40px #6aa8ff44}
.rv{opacity:0;transform:translateY(22px) scale(.98);transition:opacity .6s ease calc(var(--i,0)*90ms),transform .6s cubic-bezier(.2,.8,.2,1) calc(var(--i,0)*90ms)}.rv.in{opacity:1;transform:none}
/* hero */
.hero{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:22px}
.tile{position:relative;overflow:hidden;border-radius:16px;padding:18px;background:var(--card);border:1px solid var(--ln);cursor:pointer;transition:transform .25s}
.tile:hover{transform:translateY(-3px) rotate(-.4deg)}.tile .n{font-size:44px;font-weight:800;line-height:1}.tile .l{color:var(--mu);margin-top:6px;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.tile .em{position:absolute;right:14px;top:10px;font-size:34px;animation:bob 3s ease-in-out infinite}@keyframes bob{50%{transform:translateY(-6px)}}
.tile.r{border-color:#ff5d6c66}.tile.r .n{color:var(--rd)}.tile.g{border-color:#3ddc9766}.tile.g .n{color:var(--gr)}.tile.a{border-color:#ffb54766}.tile.a .n{color:var(--am)}
.tile:after{content:"";position:absolute;inset:0;background:linear-gradient(110deg,transparent 40%,#ffffff14 50%,transparent 60%);transform:translateX(-100%);animation:shine 4s ease-in-out infinite 1.5s}@keyframes shine{30%,100%{transform:translateX(100%)}}
/* breaking */
.red h2{color:#ff8a95}.pulse{display:inline-block;width:10px;height:10px;border-radius:50%;background:var(--rd);margin-right:10px;animation:pl 1.4s infinite}@keyframes pl{0%{box-shadow:0 0 0 0 #ff5d6caa}100%{box-shadow:0 0 0 14px #ff5d6c00}}
ul{list-style:none;padding:0;margin:0}.brk li{background:var(--card);border:1px solid #ff5d6c44;border-left:4px solid var(--rd);border-radius:12px;padding:12px 14px;margin-bottom:10px}
.bh{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.vend{background:#ff5d6c22;color:#ff8a95;font-size:12px;padding:1px 9px;border-radius:99px}.when{color:var(--am);font-size:12px}
.src{font-size:12px;margin-left:auto;text-decoration:none;opacity:.8}.src:hover{opacity:1}
.swaps{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 4px}.swap{display:inline-flex;align-items:center;gap:6px;background:#0e1428;border:1px solid var(--ln);border-radius:99px;padding:4px 12px;font-size:13px}
.swap s{color:var(--mu);text-decoration:none;background:linear-gradient(var(--rd),var(--rd)) left 55%/0 2px no-repeat;transition:background-size .5s ease calc(.4s + var(--j)*.15s)}
.swap i{font-style:normal;color:var(--mu);opacity:0;transition:opacity .3s calc(.8s + var(--j)*.15s)}.swap .nw{color:var(--gr);font-weight:700;opacity:0;transform:translateX(-10px);display:inline-block;transition:all .45s calc(.9s + var(--j)*.15s)}
.in .swap s{background-size:100% 2px}.in .swap i{opacity:1}.in .swap .nw{opacity:1;transform:none}
.act{margin-top:6px}.none{color:var(--mu);padding:10px}
.more summary{cursor:pointer;color:var(--mu);font-size:12px;list-style:none}.more summary:before{content:"▸ "}.more[open] summary:before{content:"▾ "}.more p{color:var(--mu);margin:4px 0;font-size:13px}
/* features */
.green h2{color:#7ff0c0}.flips{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:14px}
.flip{perspective:900px;height:240px;cursor:pointer;outline:none}.in3d{position:relative;width:100%;height:100%;transition:transform .7s cubic-bezier(.2,.8,.2,1);transform-style:preserve-3d}
.flip:hover .in3d,.flip.f .in3d,.flip:focus-visible .in3d{transform:rotateY(180deg)}
.face{position:absolute;inset:0;backface-visibility:hidden;-webkit-backface-visibility:hidden;border-radius:16px;padding:16px;border:1px solid #3ddc9744;overflow:hidden}
.front{background:linear-gradient(160deg,#16244a,#131a2e)}.back{background:linear-gradient(160deg,#123a2e,#131a2e);transform:rotateY(180deg);font-size:14px}
.front h3{font-size:16px;margin:10px 0 0}.ico{font-size:38px;line-height:1;margin-bottom:8px;display:inline-block;transition:transform .4s}.flip:hover .ico{transform:scale(1.15) rotate(-8deg)}.ico.sm{font-size:28px;margin:0}
.hint{position:absolute;bottom:10px;right:14px;color:var(--mu);font-size:11px}.where{color:var(--mu);font-size:12px}.back .src{position:absolute;bottom:10px;left:16px}.back p{margin:6px 0}
.pill{font-size:11px;font-weight:700;padding:2px 8px;border-radius:99px;color:#0b1020;margin-right:6px}.pill.pv{background:var(--am)}.pill.ga{background:var(--gr)}
.tool{border:1px solid var(--ln);color:var(--mu);font-size:11px;padding:1px 7px;border-radius:99px;white-space:nowrap;display:inline-block}
/* notable */
.notes{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px}.note{display:flex;gap:12px;border-top:3px solid var(--c)}.note .src{display:inline-block;margin-top:6px}
.badge{background:var(--c);color:#0b1020;font-weight:700;font-size:11px;padding:2px 8px;border-radius:99px;margin-right:6px}
/* timeline */
svg text{fill:var(--mu);font-size:11px}.dot{cursor:pointer}
#tlpath{transition:stroke-dashoffset 1.6s ease}
#tip{position:fixed;pointer-events:none;background:#000d;padding:6px 9px;border-radius:6px;font-size:12px;opacity:0;max-width:260px;z-index:10}
/* follow up */
.fu{background:var(--card);border:1px solid var(--ln);border-radius:14px;padding:12px 16px}.fu summary{cursor:pointer;font-weight:700;font-size:16px}
#fu li{padding:7px 0;border-bottom:1px solid var(--ln)}.cat{display:inline-block;width:78px;color:var(--mu);font-size:12px}
.chip{background:none;border:1px solid var(--ln);color:var(--mu);border-radius:99px;padding:3px 10px;margin:10px 6px 4px 0;cursor:pointer}.chip.on{color:var(--tx);border-color:var(--ac)}
.arch a{display:inline-block;margin:4px 8px 4px 0;padding:4px 10px;border:1px solid var(--ln);border-radius:8px;text-decoration:none}.arch a.cur{border-color:var(--ac)}
footer{margin-top:30px;color:var(--mu);font-size:12px}
.dll li{padding:5px 0;border-top:1px solid var(--ln);font-size:14px}.dll .when{display:inline-block;min-width:150px;font-weight:700}
.btn{text-decoration:none;display:inline-block}
.newb{background:var(--ac);color:#0b1020;font-size:10px;font-weight:800;padding:2px 7px;border-radius:99px;margin-right:6px;display:inline-block;animation:pop .6s cubic-bezier(.3,1.8,.5,1) both .8s}@keyframes pop{from{transform:scale(0)}to{transform:scale(1)}}
#newbar:not(:empty){margin-top:16px;padding:10px 14px;border-radius:12px;border:1px solid #6aa8ff66;background:#6aa8ff14;animation:pop .5s both}
#pl{position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:#000c;border:1px solid var(--ln);border-radius:99px;padding:6px 14px;font-size:13px;display:none;z-index:10}
@media(max-width:700px){.hero{grid-template-columns:1fr 1fr 1fr}.tile .n{font-size:30px}.tile .em{font-size:22px}}
@media(prefers-reduced-motion:reduce){*,*:before,*:after{animation:none!important;transition:none!important}.rv{opacity:1;transform:none}.swap .nw,.swap i{opacity:1;transform:none}}
@media print{.rv{opacity:1;transform:none}.btns,#prog{display:none}.flip{height:auto}.in3d{transform:none!important}.face{position:static;backface-visibility:visible;transform:none;margin-bottom:6px}.swap .nw,.swap i{opacity:1}}
</style></head><body><div id="prog"></div><div class="wrap">
<header><div><div class="sub">%SUBT%</div><h1>%HEADLINE%</h1></div>
<div class="btns">%NAV%<button class="btn play" id="play">▶ Play</button><button class="btn" id="share">🔗 Copy link</button></div></header>
<div id="newbar"></div>
<section class="hero" id="s-hero">
<div class="tile r rv" style="--i:0" data-go="s-brk"><span class="em">⚠️</span><div class="n" data-n="%NB%">0</div><div class="l">Breaking changes</div></div>
<div class="tile g rv" style="--i:1" data-go="s-feat"><span class="em">✨</span><div class="n" data-n="%NF%">0</div><div class="l">New Copilot &amp; Claude features</div></div>
<div class="tile a rv" style="--i:2" data-go="s-tl"><span class="em">⏳</span><div class="n" id="cd">–</div><div class="l" id="cdl">Next deadline</div></div>
</section>
%BODY%
<section class="sec"><h2>🗂 Archive</h2><div class="arch">%ARCH%</div></section>
<footer>Every item is checked against its linked source. Vendor benchmark numbers are vendor claims. Generated with GitHub Copilot.</footer>
</div><div id="tip"></div><div id="pl"></div>
<script>
const DL=%DL%,TODAY="%TODAY%",DAY=864e5,T0=+new Date(TODAY),RM=matchMedia("(prefers-reduced-motion: reduce)").matches;
const $=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)];
addEventListener("scroll",()=>{const h=document.documentElement;$("#prog").style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight)*100)+"%"},{passive:true});
function count(n,to){if(RM){n.textContent=to;return}let i=0;const s=setInterval(()=>{n.textContent=i;if(i++>=to)clearInterval(s)},Math.max(40,500/Math.max(to,1)))}
const io=new IntersectionObserver(es=>es.forEach(x=>{if(!x.isIntersecting)return;const t=x.target;t.classList.add("in");io.unobserve(t);
 const n=t.querySelector(".n[data-n]");if(n)count(n,+n.dataset.n);if(t.querySelector("#tl"))drawTL()}),{threshold:.15});
$$(".rv").forEach(x=>io.observe(x));
const up=DL.map(x=>({...x,ms:+new Date(x.d)})).filter(x=>x.ms>T0).sort((a,b)=>a.ms-b.ms)[0];
if(up){const days=Math.round((up.ms-T0)/DAY);$("#cd").textContent=days||"Today";$("#cdl").textContent=(days?"days until: ":"Due today: ")+up.t}else $("#cdl").textContent="No upcoming deadlines";
let drawn=0;function drawTL(){if(drawn++)return;const s=$("#tl"),W=s.clientWidth||600,ns="http://www.w3.org/2000/svg",tip=$("#tip");
 const ts=DL.map(x=>+new Date(x.d)).concat(T0),a=Math.min(...ts)-DAY*4,b=Math.max(...ts)+DAY*4,X=t=>20+(t-a)/(b-a)*(W-40);
 const mk=(t,o)=>{const e=document.createElementNS(ns,t);for(const k in o)e.setAttribute(k,o[k]);s.appendChild(e);return e};
 const L=mk("line",{id:"tlpath",x1:20,y1:50,x2:W-20,y2:50,stroke:"url(#g)","stroke-width":4,"stroke-linecap":"round"});
 const df=mk("defs",{});df.innerHTML='<linearGradient id="g"><stop offset="0" stop-color="#93a1bd"/><stop offset=".5" stop-color="#ffb547"/><stop offset="1" stop-color="#ff5d6c"/></linearGradient>';
 L.style.strokeDasharray=W;L.style.strokeDashoffset=RM?0:W;requestAnimationFrame(()=>requestAnimationFrame(()=>L.style.strokeDashoffset=0));
 const tx=X(T0);mk("line",{x1:tx,y1:24,x2:tx,y2:76,stroke:"#6aa8ff","stroke-dasharray":"4 4"});mk("text",{x:tx,y:96,"text-anchor":"middle",style:"fill:#6aa8ff;font-weight:700"}).textContent="Today";
 DL.forEach((x,i)=>{const t=+new Date(x.d),past=t<T0,now=t==T0,days=Math.round((t-T0)/DAY),cx=X(t);
  const c=mk("circle",{cx,cy:50,r:0,fill:past?"#93a1bd":now?"#ff5d6c":"#ffb547",class:"dot",opacity:past?.5:1});
  setTimeout(()=>{c.style.transition="r .4s cubic-bezier(.3,1.6,.5,1)";c.setAttribute("r",now?9:7)},RM?0:900+i*220);
  if(now&&!RM){const p=mk("circle",{cx,cy:50,r:9,fill:"none",stroke:"#ff5d6c"});p.innerHTML='<animate attributeName="r" from="9" to="22" dur="1.4s" repeatCount="indefinite"/><animate attributeName="opacity" from="1" to="0" dur="1.4s" repeatCount="indefinite"/>'}
  if(!past)mk("text",{x:cx,y:i%2?20:36,"text-anchor":"middle",style:"fill:"+(now?"#ff8a95":"#ffb547")+";font-weight:700"}).textContent=now?"today":"in "+days+"d";
  c.onmousemove=ev=>{tip.innerHTML="<b>"+x.d+"</b><br>"+x.t;tip.style.left=ev.clientX+12+"px";tip.style.top=ev.clientY+12+"px";tip.style.opacity=1};c.onmouseleave=()=>tip.style.opacity=0})}
$$(".flip").forEach(f=>{f.onclick=ev=>{if(ev.target.closest("a"))return;f.classList.toggle("f")};f.onkeydown=ev=>{if(ev.key==="Enter"||ev.key===" "){ev.preventDefault();f.classList.toggle("f")}}});
$$(".tile[data-go]").forEach(t=>t.onclick=()=>document.getElementById(t.dataset.go)?.scrollIntoView({block:"start"}));
const chips=$$(".chip");if(chips.length){chips[0].classList.add("on");
chips.forEach(c=>c.onclick=()=>{chips.forEach(x=>x.classList.toggle("on",x===c));$$("#fu li").forEach(li=>li.style.display=c.dataset.c==="All"||li.dataset.c===c.dataset.c?"":"none")})}
$("#share").onclick=function(){navigator.clipboard.writeText(location.href).then(()=>this.textContent="✅ Copied!")};
/* "New since last visit": remembered only in this browser (localStorage) */
(function(){const ks=$$("[data-k]"),nb=$("#newbar");let seen=null;try{seen=JSON.parse(localStorage.getItem("aib_seen")||"null")}catch(e){}
 const all=[...new Set(ks.map(x=>x.dataset.k))];
 if(!seen){nb.innerHTML="👋 Welcome! <b>Bookmark this page</b> (Ctrl+D). Next time, new items will be marked <span class=newb>NEW</span>.";}
 else{const s=new Set(seen),fresh=ks.filter(x=>!s.has(x.dataset.k));
  fresh.forEach(x=>{const t=x.querySelector(".bh,.front,.note>div")||x;const b=document.createElement("span");b.className="newb";b.textContent="NEW";t.prepend(b)});
  const n=new Set(fresh.map(x=>x.dataset.k)).size;nb.innerHTML=n?"🆕 <b>"+n+" new</b> since your last visit.":"✅ You're up to date. Nothing new since your last visit.";}
 try{localStorage.setItem("aib_seen",JSON.stringify([...new Set([...(seen||[]),...all])].slice(-500)))}catch(e){}})();
/* Play mode: step through sections like a short slideshow */
const steps=["s-hero","s-brk","s-feat","s-tl","s-note","s-fu"].map(id=>document.getElementById(id)).filter(Boolean);let pt=null,pi=0;
function stopPlay(){clearTimeout(pt);pt=null;$("#play").textContent="▶ Play";$("#pl").style.display="none";$$(".sec,.hero").forEach(s=>s.classList.remove("now"));$$(".flip").forEach(f=>f.classList.remove("f"))}
function step(){if(pi>=steps.length){stopPlay();return}const s=steps[pi];$$(".sec,.hero").forEach(x=>x.classList.toggle("now",x===s));s.scrollIntoView({block:"start"});
 $("#pl").style.display="block";$("#pl").textContent="▶ "+(pi+1)+" / "+steps.length+" · Esc to stop";
 if(s.id==="s-feat")$$(".flip").forEach((f,i)=>setTimeout(()=>pt&&f.classList.add("f"),1200+i*1100));
 if(s.id==="s-fu")s.querySelector("details").open=true;
 pi++;pt=setTimeout(step,s.id==="s-feat"?Math.max(8000,1600+$$(".flip").length*1100+2500):8000)}
$("#play").onclick=()=>{if(pt){stopPlay();return}pi=0;$("#play").textContent="⏸ Stop";pt=1;step()};
addEventListener("keydown",e=>{if(e.key==="Escape"&&pt)stopPlay()});
</script></body></html>'''


def week_brief(days, latest):
    """Merge the last 7 days of briefs (newest first, de-duplicated by URL)."""
    start = (date.fromisoformat(latest["date"]) - timedelta(days=6)).isoformat()
    briefs = [json.loads((DATA / f"{x}.json").read_text(encoding="utf-8")) for x in days if x >= start]
    out = {"date": latest["date"], "deadlines": latest.get("deadlines", [])}
    for key in ("breaking", "features", "major", "followup"):
        seen, items = set(), []
        for b in briefs:
            for it in b.get(key, []):
                if it["url"] + it["title"] not in seen:
                    seen.add(it["url"] + it["title"]); items.append(it)
        out[key] = items
    out["headline"] = f"This week in AI: {len(out['breaking'])} breaking changes and {len(out['features'])} new Copilot & Claude features."
    return out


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
    (SITE / "week.html").write_text(render(week_brief(days, latest), days, "", week=True), encoding="utf-8")
    (SITE / ".nojekyll").write_text("")
    print(f"built {len(days)} day(s); latest {days[0]}")


if __name__ == "__main__":
    main()
