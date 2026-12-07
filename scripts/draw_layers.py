#!/usr/bin/env python3
"""Draw docs/layers.html: an interactive picture of every layer in
config/pillzmod_pro.keymap on the real KA2 key shapes, like the Glove80
Layout Editor's layer view.

- layer list on the left; each key shows its tap legend, and a coloured
  label for what it does when held (modifier or layer)
- &trans keys show what they fall through to, faintly
- the keys that reach the selected layer are outlined, and the layer's
  combos are listed (hover one to see its keys)
- hover a key for its full binding and position name

Usage:
  draw_layers.py           write docs/layers.html
  draw_layers.py --check   exit 1 if docs/layers.html is out of date
"""

import json
import re
import sys

from dtsparse import ROOT, c_defines, keymap_layers, physical_keys, split_bindings, strip_comments

KEYMAP = ROOT / "config/pillzmod_pro.keymap"
LAYOUT = ROOT / "module/boards/shields/pillzmod_pro/pillzmod_pro-layouts.dtsi"
DEST = ROOT / "docs/layers.html"

SYM = {
    "MINUS": "-", "EQUAL": "=", "LBKT": "[", "RBKT": "]", "BSLH": "\\", "SEMI": ";", "SQT": "'",
    "SINGLE_QUOTE": "'", "GRAVE": "`", "COMMA": ",", "DOT": ".", "FSLH": "/", "SLASH": "/",
    "SPACE": "Space", "RET": "Enter", "ENTER": "Enter", "BSPC": "⌫", "DEL": "⌦", "TAB": "⇥",
    "ESC": "Esc", "CAPS": "Caps", "LEFT": "←", "RIGHT": "→", "UP": "↑", "DOWN": "↓",
    "LEFT_ARROW": "←", "RIGHT_ARROW": "→", "UP_ARROW": "↑", "DOWN_ARROW": "↓",
    "HOME": "Home", "END": "End", "PG_UP": "PgUp", "PG_DN": "PgDn", "INS": "Ins", "INSERT": "Ins",
    "PSCRN": "PrtSc", "PRINTSCREEN": "PrtSc", "SLCK": "ScrLk", "SCROLLLOCK": "ScrLk",
    "PAUSE_BREAK": "Pause", "K_APP": "Menu", "LGUI": "⌘", "RGUI": "⌘", "LALT": "⌥", "RALT": "⌥",
    "LCTRL": "⌃", "RCTRL": "⌃", "LSHFT": "⇧", "RSHFT": "⇧", "KP_NUM": "NumLk", "LOCKING_NUM": "NumLk",
    "KP_SLASH": "/", "KP_MULTIPLY": "*", "KP_ASTERISK": "*", "KP_MINUS": "-", "KP_PLUS": "+",
    "KP_ENTER": "Enter", "KP_DOT": ".", "KP_EQUAL": "=",
    "C_BRI_DN": "Bright −", "C_BRI_UP": "Bright +", "C_PREV": "Prev", "C_NEXT": "Next",
    "C_PP": "Play", "C_MUTE": "Mute", "C_VOL_DN": "Vol −", "C_VOL_UP": "Vol +",
    "LCLK": "Left click", "RCLK": "Right click", "MCLK": "Middle click", "MB4": "Back", "MB5": "Forward",
}
SHIFTED = {"N1": "!", "N2": "@", "N3": "#", "N4": "$", "N5": "%", "N6": "^", "N7": "&", "N8": "*",
           "N9": "(", "N0": ")", "MINUS": "_", "EQUAL": "+", "LBKT": "{", "RBKT": "}", "BSLH": "|",
           "SEMI": ":", "SQT": '"', "SINGLE_QUOTE": '"', "GRAVE": "~", "COMMA": "<", "DOT": ">", "FSLH": "?"}
MODS = {"C": "⌃", "A": "⌥", "S": "⇧", "G": "⌘"}
MOD_KEYS = {"LCTRL": "C", "RCTRL": "C", "LALT": "A", "RALT": "A", "LSHFT": "S", "RSHFT": "S", "LGUI": "G", "RGUI": "G"}
MOVE = {"MOVE_UP": "Mouse ↑", "MOVE_DOWN": "Mouse ↓", "MOVE_LEFT": "Mouse ←", "MOVE_RIGHT": "Mouse →",
        "SCRL_UP": "Scroll ↑", "SCRL_DOWN": "Scroll ↓", "SCRL_LEFT": "Scroll ←", "SCRL_RIGHT": "Scroll →"}


def key(k: str) -> str:
    mods = []
    while m := re.fullmatch(r"[LR]([SCAG])\((.*)\)", k):
        mods.append(m.group(1))
        k = m.group(2)
    if mods == ["S"] and k in SHIFTED:
        return SHIFTED[k]
    if m := re.fullmatch(r"(?:KP_)?N(\d)", k):
        base = m.group(1)
    else:
        base = SYM.get(k, k)
    return "".join(MODS[c] for c in "CASG" if c in mods) + base


def mod(k: str) -> tuple[str, str]:
    """Hold label and colour class for a modifier keycode."""
    c = MOD_KEYS.get(k)
    return (MODS[c], "m" + c) if c else (key(k), "mX")


def describe(b: str, names: dict[str, int], lname: list[str]) -> dict:
    """One binding -> {t: tap legend, h: hold legend, hc: hold colour class, to: layer it reaches}."""
    tok = b.split()
    name, args = tok[0][1:], tok[1:]
    lay = lambda t: names.get(t, int(t) if t.isdigit() else -1)
    L = lambda i: lname[i] if 0 <= i < len(lname) else "?"
    if name == "trans":
        return {"c": "trans"}
    if name == "none":
        return {"c": "none"}
    if name == "kp":
        return {"t": key(args[0])}
    if name == "mt" or name.startswith("HRM_"):
        h, hc = mod(args[0])
        return {"t": key(args[1]), "h": h, "hc": hc}
    if name.startswith("CAPSWord"):
        h, hc = mod(args[0])
        return {"t": "Caps Word", "h": h, "hc": hc}
    if name in ("space_v3_TKZ", "thumb_v2_TKZ", "lt"):
        i = lay(args[0])
        return {"t": key(args[1]), "h": L(i), "hc": "L", "to": i, "how": "hold"}
    if name == "mo":
        i = lay(args[0])
        return {"t": L(i), "h": "hold", "hc": "L", "to": i, "how": "hold"}
    if name in ("to", "tog"):
        i = lay(args[0])
        return {"t": L(i), "h": "switch to" if name == "to" else "toggle", "hc": "L", "to": i,
                "how": "switch to" if name == "to" else "toggle"}
    if name == "lower":
        i = names.get("LAYER_Lower", -1)
        return {"t": "Lower", "h": "2× lock", "hc": "L", "to": i, "how": "hold, or double-tap to lock"}
    if name == "sk":
        return {"t": key(args[0]), "h": "sticky", "hc": "mX"}
    if name == "mod_tab_chord_v2_TKZ":
        i = lay(args[1])
        return {"t": key(args[0]) + "⇥", "h": L(i), "hc": "L", "to": i, "how": "hold (app switcher)"}
    if name == "mod_grave":
        return {"t": key(args[0]) + "`"}
    if name == "press_two":
        return {"t": key(args[0]) + " " + key(args[1])}
    if name == "symb_dotdot_v1_TKZ":
        return {"t": ".."}
    if name == "mkp":
        return {"t": SYM.get(args[0], args[0])}
    if name in ("mmv", "msc"):
        return {"t": MOVE.get(args[0], args[0])}
    if name == "bt":
        if args[0] == "BT_SEL":
            return {"t": f"BT {int(args[1]) + 1}"}
        return {"t": {"BT_CLR": "BT clear", "BT_CLR_ALL": "BT clear all"}.get(args[0], args[0])}
    simple = {"bootloader": "Boot", "soft_off": "Off", "studio_unlock": "Studio",
              "caps_word": "Caps Word", "key_repeat": "Repeat", "bl": "Backlight"}
    if name in simple:
        return {"t": simple[name]}
    return {"t": b.lstrip("&")}


def build() -> str:
    text = strip_comments(KEYMAP.read_text())
    defs = c_defines(KEYMAP)
    pos = {k: int(v) for k, v in c_defines(ROOT / "config/kinesis_positions.h").items()
           if k.startswith("POS_") and v.isdigit()}
    posname = {v: k for k, v in pos.items()}
    layers = keymap_layers(KEYMAP)
    nodes = list(layers)
    shown = {n: m.group(1) for n in nodes if (m := re.search(rf"\b{n}\s*\{{\s*display-name\s*=\s*\"([^\"]+)\"", text))}
    lname = [shown.get(n, n) for n in nodes]
    names = {k: int(v) for k, v in defs.items() if k.startswith("LAYER_") and v.isdigit()}

    geo = [list(k) for k in physical_keys(LAYOUT)]  # w h x y rot rx ry
    if len(geo) != 89 or any(len(b) != 89 for b in layers.values()):
        sys.exit("draw_layers: expected 89 keys in the layout and in every layer")

    out = [[describe(b, names, lname) | {"b": b} for b in layers[n]] for n in nodes]
    # &trans falls through to the layers below it.
    for li in range(1, len(out)):
        for p, k in enumerate(out[li]):
            if k.get("c") == "trans":  # other layers are usually off, so show the base layer
                k["f"] = out[0][p].get("t", "")
    reach = [[] for _ in nodes]
    for li, ks in enumerate(out):
        for p, k in enumerate(ks):
            if "to" in k and 0 <= k["to"] < len(nodes) and k["to"] != li:
                reach[k["to"]].append({"from": li, "p": p, "how": k["how"]})

    combos = []
    if "combos" in text:
        body = text[text.index("combos"):]
        for name, cb in re.findall(r"(\w+)\s*\{([^{}]*key-positions[^{}]*)\}", body):
            kp = [pos[t] if t in pos else int(t) for t in re.search(r"key-positions\s*=\s*<([^>]*)>", cb).group(1).split()]
            bnd = split_bindings(re.search(r"bindings\s*=\s*<([^>]*)>", cb).group(1))[0]
            lm = re.search(r"layers\s*=\s*<([^>]*)>", cb)
            ls = [names[t] if t in names else int(t) for t in lm.group(1).split()] if lm else list(range(len(nodes)))
            d = describe(bnd, names, lname)
            label = d.get("t", bnd) + (f" ({d['h']})" if d.get("h") and d.get("hc") in ("L", "mX", "S") else "")
            combos.append({"n": name, "k": kp, "t": label, "b": bnd, "l": ls})

    data = {"layers": lname, "nodes": nodes, "keys": out, "geo": geo, "reach": reach, "combos": combos,
            "pos": [posname.get(i, str(i)) for i in range(89)]}
    js = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return PAGE.replace("__DATA__", js)


PAGE = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>KA2 Layers</title>
<!-- Generated by scripts/draw_layers.py from config/pillzmod_pro.keymap - do not edit by hand. -->
<style>
:root{color-scheme:light dark;--bg:light-dark(#f6f7f9,#14161c);--panel:light-dark(#ffffff,#1c1f27);--ink:light-dark(#16181d,#e9eaee);--mute:light-dark(#6a6f7b,#9096a3);--cap:light-dark(#ffffff,#262a35);--edge:light-dark(#d5d8de,#3a3f4c);--faint:light-dark(#b9bdc6,#565c6b);--acc:light-dark(#e8743b,#f08a4f);
--mC:light-dark(#dff5d8,#24412a);--mA:light-dark(#dcf1fb,#1f3a48);--mS:light-dark(#fdf6c9,#4a4320);--mG:light-dark(#f6e3f8,#432a48);--mX:light-dark(#eceef2,#30343f);--L:light-dark(#4cc38a,#2f9e6a);--S:light-dark(#e7e0ff,#3a3160)}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.45 -apple-system,BlinkMacSystemFont,"Segoe UI",Inter,sans-serif}
.app{display:grid;grid-template-columns:200px minmax(0,1fr);gap:20px;padding:20px max(3vw,16px);max-width:1500px;margin:0 auto}
h1{font-size:22px;margin:0 0 4px}
.sub{color:var(--mute);font-size:13px;margin:0 0 14px}
nav{display:flex;flex-direction:column;gap:6px}
nav button{all:unset;cursor:pointer;display:flex;gap:10px;align-items:center;padding:7px 10px;border-radius:10px;font-size:15px}
nav button:hover{background:var(--panel)}
nav button[aria-current=true]{background:var(--panel);box-shadow:0 0 0 1.5px var(--acc) inset;font-weight:600}
nav .n{display:inline-grid;place-items:center;width:28px;height:28px;border-radius:50%;background:var(--edge);font-weight:600;font-size:13px}
nav button[aria-current=true] .n{background:var(--acc);color:#fff}
.board{background:var(--panel);border-radius:14px;padding:14px;overflow-x:auto}
svg{display:block;width:100%;min-width:900px;height:auto}
svg text{font-family:inherit;text-anchor:middle;fill:var(--ink);pointer-events:none}
.k rect.cap{fill:var(--cap);stroke:var(--edge);stroke-width:1.2}
.k.trans rect.cap,.k.none rect.cap{fill:transparent}
.k.none rect.cap{stroke-dasharray:3 3}
.k:hover rect.cap{stroke:var(--acc);stroke-width:2.4}
.k.reach rect.cap{stroke:var(--acc);stroke-width:3}
.k.combo rect.cap{stroke:var(--acc);stroke-width:3;fill:color-mix(in srgb,var(--acc) 14%,var(--cap))}
.t{font-weight:600}.f{fill:var(--faint)!important}.hl{font-size:10.5px;font-weight:600}
.mC{fill:var(--mC)}.mA{fill:var(--mA)}.mS{fill:var(--mS)}.mG{fill:var(--mG)}.mX{fill:var(--mX)}.S{fill:var(--S)}.L{fill:var(--L)}
.L+text,.lt{fill:#fff!important}
.num{font-size:9px;fill:var(--faint)!important;text-anchor:start!important}
.info{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:20px;margin-top:16px}
.card{background:var(--panel);border-radius:14px;padding:14px 16px}
.card h2{font-size:15px;margin:0 0 8px}
#read{min-height:3em;font-size:14px}
#read code,.combo code{font:12.5px ui-monospace,Menlo,monospace;overflow-wrap:anywhere}
ul{list-style:none;margin:0;padding:0}
li.combo{padding:5px 6px;border-radius:8px;cursor:default;font-size:14px}
li.combo:hover{background:var(--bg)}
.reach-list li{font-size:14px;padding:3px 0}
.muted{color:var(--mute)}
@media(max-width:760px){.app{grid-template-columns:1fr}nav{flex-direction:row;flex-wrap:wrap}.info{grid-template-columns:1fr}}
</style>
</head>
<body>
<div class="app">
  <div><h1>KA2 layers</h1><p class="sub">Pillz Mod Pro keymap</p><nav id="nav"></nav></div>
  <main>
    <div class="board"><svg id="kb" role="img" aria-label="Keyboard layer"></svg></div>
    <div class="info">
      <div class="card"><h2 id="lt"></h2><ul class="reach-list" id="reach"></ul><div id="read" class="muted">Hover a key to see its full binding.</div></div>
      <div class="card"><h2>Combos on this layer</h2><ul id="combos"></ul></div>
    </div>
  </main>
</div>
<script>
{
const D=__DATA__;
const S=.62,P=2.5,M=10,esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
// Keys rotate by r/100 degrees (clockwise) around (rx,ry), as in ZMK's physical layout.
const rot=([w,h,x,y,r,rx,ry])=>{const a=r/100*Math.PI/180,c=Math.cos(a),s=Math.sin(a);
  return [[x,y],[x+w,y],[x,y+h],[x+w,y+h]].map(([px,py])=>[rx+(px-rx)*c-(py-ry)*s,ry+(px-rx)*s+(py-ry)*c])};
const pts=D.geo.flatMap(rot),X0=Math.min(...pts.map(p=>p[0])),Y0=Math.min(...pts.map(p=>p[1]));
const W=(Math.max(...pts.map(p=>p[0]))-X0)*S+2*M,H=(Math.max(...pts.map(p=>p[1]))-Y0)*S+2*M;
const kb=document.getElementById('kb');kb.setAttribute('viewBox',`0 0 ${W} ${H}`);
let cur=0;
const legend=(l,p)=>{const k=D.keys[l][p];return k.t||k.f||'K'+p};
const fit=(s,w)=>{const n=[...s].length,f=Math.min(15,(w-8)/(n*.62));return Math.max(9,f)};
function draw(){
  const ks=D.keys[cur],reach=new Set(cur?D.reach[cur].map(r=>r.p):[]);
  let o='';
  D.geo.forEach(([w,h,x,y,r,rx,ry],p)=>{
    const k=ks[p],X=M+(x-X0)*S+P,Y=M+(y-Y0)*S+P,KW=w*S-2*P,KH=h*S-2*P,cx=X+KW/2;
    const tf=r?` transform="rotate(${r/100} ${M+(rx-X0)*S} ${M+(ry-Y0)*S})"`:'';
    const cls=['k',k.c||'',reach.has(p)?'reach':''].join(' ');
    o+=`<g class="${cls}" data-p="${p}"${tf}><rect class="cap" x="${X}" y="${Y}" width="${KW}" height="${KH}" rx="6"/>`;
    o+=`<text class="num" x="${X+4}" y="${Y+10}">${p}</text>`;
    const hasH=!!k.h, ty=hasH?Y+KH/2-2:Y+KH/2+5;
    if(k.c==='trans'){if(k.f)o+=`<text class="f" x="${cx}" y="${Y+KH/2+5}" font-size="${fit(k.f,KW)}">${esc(k.f)}</text>`;}
    else if(k.t){o+=`<text class="t" x="${cx}" y="${ty}" font-size="${fit(k.t,KW)}">${esc(k.t)}</text>`;}
    if(hasH){const hw=Math.min(KW-6,Math.max(28,[...k.h].length*6.4+10)),hy=Y+KH-17;
      o+=`<rect class="${k.hc}" x="${cx-hw/2}" y="${hy}" width="${hw}" height="14" rx="4"/><text class="hl${k.hc==='L'?' lt':''}" x="${cx}" y="${hy+10.5}">${esc(k.h)}</text>`;}
    o+='</g>';
  });
  kb.innerHTML=o;
  document.getElementById('lt').textContent=`${cur} · ${D.layers[cur]}`;
  const r=D.reach[cur];
  document.getElementById('reach').innerHTML=cur===0?'<li class="muted">Base layer: always active.</li>':
    r.length?r.map(x=>`<li>Reached from <b>${esc(D.layers[x.from])}</b>: <b>${esc(legend(x.from,x.p))}</b> key (K${x.p}), ${esc(x.how)}</li>`).join(''):'<li class="muted">Not reached by any key (combos may switch to it).</li>';
  const cs=D.combos.filter(c=>c.l.includes(cur));
  document.getElementById('combos').innerHTML=cs.length?cs.map((c,i)=>`<li class="combo" data-c="${D.combos.indexOf(c)}"><b>${esc(c.t)}</b> <span class="muted">${c.k.map(p=>esc(legend(0,p))).join(' + ')}</span></li>`).join(''):'<li class="muted">None.</li>';
  document.querySelectorAll('nav button').forEach((b,i)=>b.setAttribute('aria-current',i===cur));
}
document.getElementById('nav').innerHTML=D.layers.map((n,i)=>`<button data-l="${i}"><span class="n">${i}</span>${esc(n)}</button>`).join('');
document.getElementById('nav').addEventListener('click',e=>{const b=e.target.closest('button');if(b){cur=+b.dataset.l;try{history.replaceState(null,'','#'+D.layers[cur].replace(/[^A-Za-z0-9-]/g,'-'))}catch(_){}draw()}});
const read=document.getElementById('read');
kb.addEventListener('pointerover',e=>{const g=e.target.closest('[data-p]');if(!g)return;const p=+g.dataset.p,k=D.keys[cur][p];
  read.classList.remove('muted');read.innerHTML=`Key ${p} <code>${esc(D.pos[p])}</code>: <code>${esc(k.b)}</code>${k.c==='trans'&&k.f?` (falls through to <b>${esc(k.f)}</b>)`:''}`});
kb.addEventListener('click',e=>{const g=e.target.closest('[data-p]');if(!g)return;const k=D.keys[cur][+g.dataset.p];if(k.to!==undefined&&k.to>=0){cur=k.to;draw()}});
const cl=document.getElementById('combos');
cl.addEventListener('pointerover',e=>{const li=e.target.closest('[data-c]');document.querySelectorAll('.k.combo').forEach(g=>g.classList.remove('combo'));if(!li)return;
  const c=D.combos[+li.dataset.c];c.k.forEach(p=>kb.querySelector(`[data-p="${p}"]`)?.classList.add('combo'));read.classList.remove('muted');read.innerHTML=`Combo <code>${esc(c.n)}</code>: <code>${esc(c.b)}</code>`});
cl.addEventListener('pointerleave',()=>document.querySelectorAll('.k.combo').forEach(g=>g.classList.remove('combo')));
const h=decodeURIComponent(location.hash.slice(1));const hi=D.layers.findIndex(n=>n.replace(/[^A-Za-z0-9-]/g,'-')===h);if(hi>=0)cur=hi;
draw();
}
</script>
</body>
</html>
"""


def main():
    html = build()
    if "--check" in sys.argv[1:]:
        if not DEST.exists() or DEST.read_text() != html:
            sys.exit("draw_layers: docs/layers.html is out of date: run `just layers`")
        print("draw_layers: OK")
        return
    DEST.write_text(html)
    print(f"draw_layers: wrote {DEST.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
