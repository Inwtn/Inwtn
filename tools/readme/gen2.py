"""GitHub profile README, night edition: sumi-black panels, gold leaf lines, vermilion seals and the
dragon print as the hero. Every asset is an SVG with its art and fonts embedded and CSS animations."""
import base64, json, math, os, random, sys
sys.path.insert(0, os.path.dirname(__file__))
from fontkit import fonts, D, FILES
from fontTools.ttLib import TTFont
import cv2

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'out2', 'assets'); os.makedirs(OUT, exist_ok=True)
C = json.load(open(os.path.join(HERE, 'content.json')))
BG, PANEL, PANEL2, GOLD, GOLD2, V, V2, CREAM, MUTED, IND = '#0b0a09', '#12100e', '#181512', '#c9a45a', '#8a6d35', '#c8402e', '#e0533c', '#efe6d2', '#9b8f7f', '#22375a'

_m = {}
def width(fam, text, size):
    if fam not in _m:
        f = TTFont(os.path.join(D, FILES[fam])); _m[fam] = (f.getBestCmap(), f['hmtx'].metrics, f['head'].unitsPerEm)
    cmap, hm, upm = _m[fam]
    return sum(hm.get(cmap.get(ord(ch), '.notdef'), (upm // 2, 0))[0] for ch in text) * size / upm
def wrap(fam, text, size, maxw):
    lines, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if width(fam, t, size) > maxw and cur: lines.append(cur); cur = w
        else: cur = t
    return lines + ([cur] if cur else [])
def esc(t): return t.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
def img64(path, mime=None, maxw=None, q=78):
    if maxw:
        im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        if im.shape[1] > maxw: im = cv2.resize(im, (maxw, int(maxw * im.shape[0] / im.shape[1])), interpolation=cv2.INTER_AREA)
        ext = '.webp' if path.endswith('.webp') else '.jpg'
        ok, buf = cv2.imencode(ext, im, [cv2.IMWRITE_WEBP_QUALITY if ext == '.webp' else cv2.IMWRITE_JPEG_QUALITY, q]); data = buf.tobytes()
    else: data = open(path, 'rb').read()
    mime = mime or ('image/webp' if path.endswith('.webp') else 'image/jpeg')
    return f'data:{mime};base64,{base64.b64encode(data).decode()}'
def svg(w, h, body, css='', fnt='', label=''):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">'
            f'{fnt}<style>{css}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>{body}</svg>')

# shared ornaments -------------------------------------------------------------
GLOW = '<filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
def seigaiha(id_, fg, bg, r=14, op=1):
    arcs = ''.join(f'<circle cx="{cx}" cy="{cy}" r="{rr:.1f}" fill="none" stroke="{fg}" stroke-width="1" stroke-opacity="{op}"/>' for cx, cy in [(0, r), (2 * r, r), (r, 2 * r), (3 * r, 2 * r), (-r, 2 * r)]
                   for rr in [r * .95, r * .7, r * .45, r * .2])
    return f'<pattern id="{id_}" width="{2*r}" height="{r}" patternUnits="userSpaceOnUse"><rect width="{2*r}" height="{r}" fill="{bg}"/>{arcs}</pattern>'
def kumo(x, y, s, col, flip=1):
    """a small auspicious-cloud scroll, the corner ornament of the prints"""
    return (f'<g transform="translate({x} {y}) scale({s*flip} {s})" fill="none" stroke="{col}" stroke-width="{1.6/s:.2f}" stroke-linecap="round">'
            f'<path d="M0 0 H 26 a 8 8 0 1 0 -8 -8 a 5 5 0 1 1 5 -5"/><path d="M0 0 V 26 a 8 8 0 1 0 -8 -8"/></g>')
def corners(w, h, col=GOLD, pad=10, s=1):
    return (kumo(pad, pad + 0, s, col) + kumo(w - pad, pad, s, col, -1) +
            f'<g transform="translate(0 {h}) scale(1 -1)">{kumo(pad, pad, s, col)}{kumo(w - pad, pad, s, col, -1)}</g>')
def frame(w, h, r=6):
    return (f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{r}" fill="none" stroke="{GOLD2}" stroke-opacity=".7"/>'
            f'<rect x="6" y="6" width="{w-12}" height="{h-12}" rx="{max(0,r-3)}" fill="none" stroke="{GOLD}" stroke-opacity=".25"/>')
def sheen(w, h, dur=7, delay=0, id_='sh'):
    """a band of light that sweeps across the gold frame now and then"""
    return (f'<defs><linearGradient id="{id_}g" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#ffe3a3" stop-opacity=".55"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
            f'<mask id="{id_}m"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="6" fill="none" stroke="#fff" stroke-width="2.5"/></mask></defs>'
            f'<g mask="url(#{id_}m)"><rect class="{id_}" x="-200" y="0" width="200" height="{h}" fill="url(#{id_}g)"/></g>'), \
           f'.{id_}{{animation:{id_}k {dur}s ease-in-out {delay}s infinite}}@keyframes {id_}k{{0%{{transform:translateX(0)}}35%,100%{{transform:translateX({w+400}px)}}}}'
def embers(w, h, n, seed, cols=(V, '#e98a5a', GOLD), y0=None):
    r = random.Random(seed); out = ''
    for _ in range(n):
        x = r.uniform(0, w); yy = y0 if y0 is not None else h + 10
        out += (f'<circle class="em" cx="{x:.0f}" cy="{yy:.0f}" r="{r.uniform(.8,2.2):.1f}" fill="{r.choice(cols)}" '
                f'style="--dx:{r.uniform(-60,60):.0f}px;--dy:-{r.uniform(h*.5,h*1.1):.0f}px;animation-duration:{r.uniform(6,12):.1f}s;animation-delay:-{r.uniform(0,12):.1f}s"/>')
    return out, '.em{animation:rise linear infinite;opacity:0}@keyframes rise{0%{transform:translate(0,0);opacity:0}15%{opacity:.9}100%{transform:translate(var(--dx),var(--dy));opacity:0}}'
def petals(w, h, n, seed):
    r = random.Random(seed); out = ''
    for _ in range(n):
        out += (f'<ellipse class="pt" cx="0" cy="0" rx="{r.uniform(3,5):.1f}" ry="{r.uniform(1.6,2.6):.1f}" fill="{V if r.random()<.6 else "#e8a3ac"}" '
                f'style="--x:{r.uniform(0,w):.0f}px;--dx:{r.uniform(-160,-40):.0f}px;--h:{h+30}px;animation-duration:{r.uniform(9,17):.1f}s;animation-delay:-{r.uniform(0,17):.1f}s"/>')
    return out, '.pt{animation:fall linear infinite}@keyframes fall{from{transform:translate(var(--x),-20px) rotate(0)}to{transform:translate(calc(var(--x) + var(--dx)),var(--h)) rotate(600deg)}}'

# 1. banner: the dragon print, alive with embers and petals, the name pressed in gold ------------------------------
def banner():
    W, H = 1200, 480
    kana = C['site']['kana']
    fnt = fonts(Mincho='Isaac Almeida', Body='Software engineer at 3D Lab', Brush=kana + '技龍', Mono='ERP · INTEGRATIONS · AUTOMATION · APPLIED AI')
    pet, pcss = petals(W, H, 18, 3); emb, ecss = embers(W, H, 26, 9)
    sh, shcss = sheen(W, H, 9, 1.5, 'bs')
    css = f'''.t{{font-family:Mincho;font-size:70px;fill:{CREAM};letter-spacing:-1px}}
.k{{font-family:Brush;font-size:22px;fill:{V2};letter-spacing:4px}}.s{{font-family:Body;font-size:22px;fill:#d9cfbd}}
.m{{font-family:Mono;font-size:12px;fill:{GOLD};letter-spacing:3.5px}}
.art{{transform-origin:62% 40%;animation:kb 26s ease-in-out infinite alternate}}@keyframes kb{{from{{transform:scale(1.02)}}to{{transform:scale(1.09) translate(-14px,6px)}}}}
.reveal{{animation:wipe 2.2s cubic-bezier(.45,.05,.3,1) .4s both}}.wet{{animation:wet 2.6s ease .4s both}}@keyframes wet{{0%{{opacity:0}}40%{{opacity:.55}}100%{{opacity:0}}}}
.dr{{opacity:0;transform-box:fill-box;transform-origin:center;animation:drop .35s cubic-bezier(.3,1.8,.5,1) forwards}}@keyframes drop{{from{{opacity:0;transform:scale(0)}}to{{opacity:.85;transform:scale(1)}}}}@keyframes wipe{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 -5% 0 0)}}}}
.up{{animation:up 1.1s ease 1.3s both}}.up2{{animation-delay:1.6s}}@keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
.seal{{transform-box:fill-box;transform-origin:center;animation:stamp .55s cubic-bezier(.3,1.7,.5,1) 2s both}}@keyframes stamp{{from{{opacity:0;transform:scale(2) rotate(-12deg)}}to{{opacity:1;transform:scale(1) rotate(-5deg)}}}}
.line{{stroke-dasharray:420;stroke-dashoffset:420;animation:draw 1.6s ease 1.5s forwards}}@keyframes draw{{to{{stroke-dashoffset:0}}}}
.eye{{animation:eye 4s ease-in-out infinite}}@keyframes eye{{50%{{opacity:.15}}}}
{pcss}{ecss}{shcss}'''
    NW = 480; NH = NW * 223 / 1415
    NAME = img64(os.path.join(HERE, 'art/name-ink.png'), mime='image/webp', maxw=1415, q=90) if False else 'data:image/png;base64,' + base64.b64encode(cv2.imencode('.webp', cv2.imread(os.path.join(HERE, 'art/name-ink.png'), cv2.IMREAD_UNCHANGED), [cv2.IMWRITE_WEBP_QUALITY, 90])[1].tobytes()).decode()
    NAME = NAME.replace('data:image/png', 'data:image/webp')
    sx = 58 + NW + 44
    k_ = max(1100 / 1672, 560 / 941); ox_ = 120 + (1100 - 1672 * k_) / 2; oy_ = -40 + (560 - 941 * k_) / 2
    EX = lambda x: ox_ + x * k_; EY = lambda y: oy_ + y * k_
    body = f'''<defs>{GLOW}
<filter id="bleed" x="-5%" y="-20%" width="110%" height="140%"><feGaussianBlur stdDeviation="3"/></filter>
<linearGradient id="shade" x1="0" x2="1"><stop offset="0" stop-color="{BG}" stop-opacity="1"/><stop offset=".12" stop-color="{BG}" stop-opacity="1"/><stop offset=".45" stop-color="{BG}" stop-opacity=".72"/><stop offset=".72" stop-color="{BG}" stop-opacity=".04"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>
<linearGradient id="foot" x1="0" y1="0" x2="0" y2="1"><stop offset=".72" stop-color="{BG}" stop-opacity="0"/><stop offset="1" stop-color="{BG}" stop-opacity=".9"/></linearGradient>
<radialGradient id="eg"><stop offset="0" stop-color="#ffb347" stop-opacity=".9"/><stop offset="1" stop-color="#ffb347" stop-opacity="0"/></radialGradient>
<clipPath id="cl"><rect width="{W}" height="{H}" rx="8"/></clipPath></defs>
<g clip-path="url(#cl)">
<rect width="{W}" height="{H}" fill="{BG}"/>
<g class="art"><image href="{img64(os.path.join(HERE,'art/banner.jpg'), maxw=1300, q=70)}" x="120" y="-40" width="1100" height="560" preserveAspectRatio="xMidYMid slice"/>
  <circle class="eye" cx="{EX(915):.0f}" cy="{EY(275):.0f}" r="9" fill="url(#eg)"/><circle class="eye" cx="{EX(967):.0f}" cy="{EY(271):.0f}" r="8" fill="url(#eg)"/></g>
<rect width="{W}" height="{H}" fill="url(#shade)"/><rect width="{W}" height="{H}" fill="url(#foot)"/>
{emb}{pet}
<text class="k up" x="66" y="150">{kana}</text>
<g class="reveal"><image class="wet" href="{NAME}" x="58" y="{232-NH+10:.0f}" width="{NW}" height="{NH:.0f}" filter="url(#bleed)"/><image href="{NAME}" x="58" y="{232-NH+10:.0f}" width="{NW}" height="{NH:.0f}"/></g>
{''.join(f'<circle class="dr" cx="{cx}" cy="{cy}" r="{rr}" fill="{CREAM}" style="animation-delay:{d}s"/>' for cx, cy, rr, d in [(96, 150, 2.6, .7), (210, 238, 1.8, 1.0), (300, 146, 3.1, 1.2), (395, 242, 2.0, 1.5), (470, 152, 1.6, 1.7), (520, 236, 2.4, 1.9)])}
<g class="seal"><rect x="{sx-26:.0f}" y="168" width="52" height="52" rx="5" fill="{V}"/><text x="{sx:.0f}" y="206" font-family="Brush" font-size="36" fill="{CREAM}" text-anchor="middle">技</text></g>
<path class="line" d="M66 262 H 530" stroke="{GOLD}" stroke-width="1.2"/>
<text class="s up" x="66" y="300">Software engineer at 3D Lab</text>
<text class="m up up2" x="67" y="338">ERP · INTEGRATIONS · AUTOMATION · APPLIED AI</text>
{sh}{corners(W, H, GOLD, 16, 1.1)}
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".8"/>
</g>'''
    return svg(W, H, body, css, fnt, 'Isaac Almeida, software engineer at 3D Lab')

# 2. section heading ----------------------------------------------------------------------------------------------
def heading(n, kanji, title):
    W, H = 1200, 92
    fnt = fonts(Brush=kanji, Mincho=title, Mono=f'{n:02d}')
    sh, shcss = sheen(W, H, 8, n * .7, 'hs')
    tw = width('Mincho', title, 34)
    css = f'''.n{{font-family:Mono;font-size:13px;fill:{GOLD};letter-spacing:2px}}.t{{font-family:Mincho;font-size:34px;fill:{CREAM}}}
.k{{font-family:Brush;font-size:30px;fill:{CREAM}}}.seal{{transform-box:fill-box;transform-origin:center;animation:sw 6s ease-in-out infinite}}@keyframes sw{{50%{{transform:rotate(-6deg)}}}}
.ln{{stroke-dasharray:6 10;animation:flow 2.4s linear infinite}}@keyframes flow{{to{{stroke-dashoffset:-32}}}}
.dot{{animation:pulse 2.6s ease-in-out infinite}}@keyframes pulse{{50%{{opacity:.3}}}}{shcss}'''
    sw_ = max(58, width('Brush', kanji, 30) + 22)
    x2 = 48 + 40 + sw_ + 20
    body = f'''<defs>{GLOW}{seigaiha('sg', GOLD, PANEL, 10, .14)}</defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="url(#sg)"/>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{PANEL}" opacity=".72"/>
<text class="n" x="30" y="52">{n:02d}</text>
<g class="seal"><rect x="{48+40-6}" y="22" width="{sw_:.0f}" height="48" rx="4" fill="{V}"/><text class="k" x="{48+40-6+sw_/2:.0f}" y="57" text-anchor="middle">{kanji}</text></g>
<text class="t" x="{x2:.0f}" y="58">{esc(title)}</text>
<path class="ln" d="M{x2+tw+28:.0f} 46 H {W-70}" stroke="{GOLD}" stroke-opacity=".55" stroke-width="1.4"/>
<circle class="dot" cx="{W-48}" cy="46" r="6" fill="{V2}" filter="url(#glow)"/>
{sh}<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>'''
    return svg(W, H, body, css, fnt, title)

# 3. about: a scroll-terminal that types, with the oni guarding it -----------------------------------------------
def about():
    W, H = 1200, 430
    lines = [('whoami', 'Isaac Almeida, software engineer at 3D Lab'),
             ('cat focus.txt', 'ERP modules, integrations, automation, applied generative AI'),
             ('cat origin.txt', '4+ years closing the books in finance, then software'),
             ('cat way.txt', 'understand the process before the first line of code'),
             ('echo $STATUS', 'building internal ERP modules and a film-like portfolio')]
    alltext = 'isaac@3dlab:~$ ' + ''.join(a + b for a, b in lines) + '▌'
    fnt = fonts(Mono=alltext + 'isaac@3dlab — scroll 巻物', Brush='鬼巻物初めまして')
    css = [f'''.p{{font-family:Mono;font-size:15px;fill:{GOLD}}}.c{{font-family:Mono;font-size:15px;fill:{CREAM}}}.o{{font-family:Mono;font-size:15px;fill:{MUTED}}}
.tb{{font-family:Mono;font-size:12px;fill:{MUTED};letter-spacing:1px}}.v{{font-family:Brush;font-size:30px;fill:{V2}}}
.cur{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.oni{{animation:bob 7s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(-6px)}}}}
.glowr{{animation:gl 5s ease-in-out infinite}}@keyframes gl{{50%{{opacity:.35}}}}''']
    rows, y, t = '', 104, .6
    for i, (cmd, out) in enumerate(lines):
        cw = width('Mono', 'isaac@3dlab:~$ ' + cmd, 15)
        n = len(cmd)
        css.append(f'.c{i}{{clip-path:inset(0 100% 0 0);animation:ty{i} {n*.07:.2f}s steps({n}) {t:.2f}s forwards}}@keyframes ty{i}{{to{{clip-path:inset(0 0 0 0)}}}}'
                   f'.r{i}{{opacity:0;animation:show .3s ease {t+n*.07+.25:.2f}s forwards}}')
        rows += (f'<text class="p" x="44" y="{y}">isaac@3dlab<tspan fill="{MUTED}">:~$</tspan></text>'
                 f'<g class="c{i}"><text class="c" x="{44+width("Mono","isaac@3dlab:~$ ",15):.0f}" y="{y}">{esc(cmd)}</text></g>'
                 f'<text class="o r{i}" x="44" y="{y+26}">› {esc(out)}</text>')
        t += n * .07 + .9; y += 62
    css.append('@keyframes show{to{opacity:1}}')
    css.append(f'.cur{{opacity:0;animation:show 0s {t:.2f}s forwards,blink 1s steps(1) {t:.2f}s infinite}}')
    body = f'''<defs>{GLOW}<radialGradient id="rg"><stop offset="0" stop-color="{V}" stop-opacity=".45"/><stop offset="1" stop-color="{V}" stop-opacity="0"/></radialGradient>
<radialGradient id="fade" cx=".55" cy=".45" r=".62"><stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient><mask id="om"><rect x="770" y="46" width="430" height="{H-47}" fill="url(#fade)"/></mask></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{PANEL}"/>
<rect x="1" y="1" width="{W-2}" height="44" rx="8" fill="{PANEL2}"/><path d="M1 44 H {W-1}" stroke="{GOLD2}" stroke-opacity=".5"/>
<g><rect x="22" y="15" width="14" height="14" rx="2" fill="{V}"/><rect x="42" y="15" width="14" height="14" rx="2" fill="{GOLD}"/><rect x="62" y="15" width="14" height="14" rx="2" fill="#5d6b4f"/></g>
<text class="tb" x="{W/2-120}" y="27">isaac@3dlab — scroll 巻物</text>
{rows}<rect class="cur" x="44" y="{y-14}" width="9" height="18" fill="{CREAM}"/>
<circle class="glowr" cx="990" cy="250" r="190" fill="url(#rg)"/>
<g mask="url(#om)"><g class="oni"><image href="{img64(os.path.join(HERE,'art/oni.webp'))}" x="790" y="52" width="400" height="{400*1.112:.0f}"/></g></g>
<text class="v" x="770" y="110" style="writing-mode:vertical-rl">鬼</text>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>{corners(W, H, GOLD, 12, .9)}'''
    return svg(W, H, body, ''.join(css), fnt, 'whoami: Isaac Almeida, software engineer at 3D Lab')

# 4. project card ------------------------------------------------------------------------------------------------
STATUS = {'recon': 'shipped', 'stream': 'live demo', 'lupa': 'shipped', 'mneme': 'evolving', 'sync': 'shipped', 'lab': 'ongoing'}
ACCENT = {'recon': GOLD, 'stream': V2, 'lupa': '#b46a8a', 'mneme': '#7fa3c9', 'sync': '#8fae7a', 'lab': '#e8a3ac'}
def card(p, i):
    W, H = 600, 300
    pid, ac = p['id'], ACCENT[p['id']]
    name, kind, lede = p['name']['en'], p['kind']['en'], p['lede']['en']
    lines = wrap('Body', lede, 15.5, 318)[:4]
    tags = [c.strip() for c in p['stack'].split(',')][:4]
    meta = f'{i:02d}'
    fnt = fonts(Mincho=name, Body=lede, Brush=p['kanji'], Mono=meta + kind.upper() + ' · '.join(tags) + STATUS[pid] + '↗●')
    sh, shcss = sheen(W, H, 8, i * 1.1, 'cs')
    css = f'''.n{{font-family:Mincho;font-size:30px;fill:{CREAM}}}.b{{font-family:Body;font-size:15.5px;fill:#cfc5b4}}
.m{{font-family:Mono;font-size:11px;fill:{ac};letter-spacing:2px}}.g{{font-family:Mono;font-size:11px;fill:{MUTED}}}.k{{font-family:Brush;font-size:30px;fill:{CREAM}}}
.art{{transform-origin:center;animation:kb 18s ease-in-out infinite alternate}}@keyframes kb{{from{{transform:scale(1.04)}}to{{transform:scale(1.16) translate(-8px,4px)}}}}
.in{{opacity:0;animation:in .8s ease forwards}}.d1{{animation-delay:.25s}}.d2{{animation-delay:.45s}}.d3{{animation-delay:.65s}}
@keyframes in{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:none}}}}
.seal{{transform-box:fill-box;transform-origin:center;animation:stamp .5s cubic-bezier(.3,1.7,.5,1) .9s both}}@keyframes stamp{{from{{opacity:0;transform:scale(1.9) rotate(-14deg)}}to{{opacity:1;transform:rotate(-5deg)}}}}
.ar{{font-family:Mono;font-size:16px;fill:{ac};animation:nudge 2.4s ease-in-out infinite}}@keyframes nudge{{50%{{transform:translate(3px,-3px)}}}}
.st{{animation:pulse 2.4s ease-in-out infinite}}@keyframes pulse{{50%{{opacity:.3}}}}{shcss}'''
    ax, aw = 378, 206
    tagx, tagsvg = 30, ''
    for t in tags:
        tw = width('Mono', t, 11) + 18
        if tagx + tw > ax - 12: break
        tagsvg += f'<rect x="{tagx:.0f}" y="244" width="{tw:.0f}" height="22" rx="11" fill="none" stroke="{ac}" stroke-opacity=".55"/><text class="g" x="{tagx+9:.0f}" y="259">{esc(t)}</text>'
        tagx += tw + 6
    body = f'''<defs>{GLOW}<clipPath id="ac"><rect x="{ax}" y="16" width="{aw}" height="{H-32}" rx="5"/></clipPath>
<linearGradient id="af" x1="0" x2="1"><stop offset="0" stop-color="{PANEL}"/><stop offset=".35" stop-color="{PANEL}" stop-opacity="0"/></linearGradient>
<linearGradient id="top" x1="0" x2="1"><stop offset="0" stop-color="{ac}"/><stop offset="1" stop-color="{ac}" stop-opacity="0"/></linearGradient></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{PANEL}"/>
<g clip-path="url(#ac)"><g class="art"><image href="{img64(os.path.join(HERE, f'art/{pid}.jpg'), q=74)}" x="{ax}" y="16" width="{aw}" height="{H-32}" preserveAspectRatio="xMidYMid slice"/></g>
<rect x="{ax}" y="16" width="{aw}" height="{H-32}" fill="url(#af)"/></g>
<rect x="{ax}" y="16" width="{aw}" height="{H-32}" rx="5" fill="none" stroke="{GOLD}" stroke-opacity=".35"/>
<g class="seal"><rect x="{ax+aw-60}" y="{H-76}" width="44" height="44" rx="4" fill="{V}"/><text class="k" x="{ax+aw-38}" y="{H-43}" text-anchor="middle">{p['kanji']}</text></g>
<rect x="1" y="1" width="{W-2}" height="3" rx="1.5" fill="url(#top)"/>
<text class="m in" x="30" y="44">{meta}  {esc(kind.upper())}</text>
<text class="n in d1" x="29" y="86">{esc(name)}</text>
<g class="in d2">{''.join(f'<text class="b" x="30" y="{122+k*23}">{esc(l)}</text>' for k, l in enumerate(lines))}</g>
<g class="in d3">{tagsvg}</g>
<circle class="st" cx="36" cy="{H-14-3}" r="0" fill="{ac}"/>
<g><rect x="{ax+10}" y="26" width="{width('Mono', STATUS[pid], 11)+34:.0f}" height="22" rx="11" fill="{BG}" fill-opacity=".82" stroke="{ac}" stroke-opacity=".6"/>
<circle class="st" cx="{ax+22}" cy="37" r="3.5" fill="{ac}"/><text class="g" x="{ax+31}" y="41" fill="#e6dccb">{STATUS[pid]}</text></g>
<text class="ar" x="{ax-22}" y="46" text-anchor="end">↗</text>
{sh}<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".7"/>'''
    return svg(W, H, body, css, fnt, f'{name}: {lede}')

# 5. journey: a night path of lanterns, each lights up in turn -----------------------------------------------------
def journey():
    W = 1200; items = C['journey']
    allt = ''.join(j['when']['en'] + j['what']['en'] + j['text']['en'] for j in items)
    fnt = fonts(Mincho=allt, Body=allt, Mono=allt.upper(), Brush='歩み')
    H = 120 + len(items) * 96
    css = [f'''.w{{font-family:Mono;font-size:11.5px;fill:{GOLD};letter-spacing:1.5px}}.h{{font-family:Mincho;font-size:23px;fill:{CREAM}}}
.x{{font-family:Body;font-size:16px;fill:#bfb5a4}}.path{{stroke-dasharray:6 8;animation:flow 3s linear infinite}}@keyframes flow{{to{{stroke-dashoffset:-28}}}}
.row{{opacity:0;animation:row .8s ease forwards}}@keyframes row{{from{{opacity:0;transform:translateX(-12px)}}to{{opacity:1;transform:none}}}}
.halo{{animation:flick 3.2s ease-in-out infinite}}@keyframes flick{{0%,100%{{opacity:.9}}45%{{opacity:.55}}55%{{opacity:.8}}}}''']
    rows, y = '', 92
    for k, j in enumerate(items):
        d = .4 + k * .45
        lx = 96
        rows += (f'<g class="row" style="animation-delay:{d:.2f}s">'
                 f'<circle class="halo" cx="{lx}" cy="{y}" r="26" fill="url(#lg)" style="animation-delay:-{k*.8:.1f}s"/>'
                 f'<path d="M{lx-11} {y-15} Q {lx-16} {y} {lx-11} {y+15} H {lx+11} Q {lx+16} {y} {lx+11} {y-15} Z" fill="{V}" stroke="#2a0d08" stroke-width="1.5"/>'
                 + ''.join(f'<path d="M{lx-14} {y-9+q*6} H {lx+14}" stroke="#2a0d08" stroke-opacity=".5"/>' for q in range(4)) +
                 f'<rect x="{lx-6}" y="{y-19}" width="12" height="4" fill="#2a0d08"/><rect x="{lx-6}" y="{y+15}" width="12" height="4" fill="#2a0d08"/>'
                 f'<text class="w" x="150" y="{y-12}">{esc(j["when"]["en"].upper())}</text><text class="h" x="150" y="{y+16}">{esc(j["what"]["en"])}</text>'
                 + (f'<text class="x" x="150" y="{y+40}">{esc(j["text"]["en"])}</text>' if j['text']['en'] else '') + '</g>')
        y += 96
    body = f'''<defs><radialGradient id="lg"><stop offset="0" stop-color="#ffb066" stop-opacity=".75"/><stop offset="1" stop-color="#ffb066" stop-opacity="0"/></radialGradient>
{seigaiha('sg', '#3b5b8c', '#101826', 16, .35)}<linearGradient id="vf" x1="0" x2="1"><stop offset=".35" stop-color="{PANEL}"/><stop offset="1" stop-color="{PANEL}" stop-opacity=".2"/></linearGradient></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="url(#sg)"/><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="url(#vf)"/>
<path class="path" d="M96 60 V {H-40}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1.5"/>
<text x="{W-70}" y="80" font-family="Brush" font-size="56" fill="{CREAM}" fill-opacity=".85" style="writing-mode:vertical-rl">歩み</text>
{rows}<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>{corners(W, H, GOLD, 12, .9)}'''
    return svg(W, H, body, ''.join(css), fnt, 'Journey')

# 6. contact pill ----------------------------------------------------------------------------------------------------
def contact(kanji, label, sub, ac):
    W, H = 390, 84
    fnt = fonts(Brush=kanji, Mincho=label, Mono=sub + '↗')
    sh, shcss = sheen(W, H, 6, random.Random(label).uniform(0, 3), 'ks')
    css = f'''.k{{font-family:Brush;font-size:28px;fill:{CREAM}}}.t{{font-family:Mincho;font-size:21px;fill:{CREAM}}}.l{{font-family:Mono;font-size:11px;fill:{MUTED}}}
.ar{{font-family:Mono;font-size:16px;fill:{ac};animation:nudge 2.4s ease-in-out infinite}}@keyframes nudge{{50%{{transform:translate(3px,-3px)}}}}{shcss}'''
    body = f'''<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{PANEL}"/><rect x="1" y="1" width="4" height="{H-2}" rx="2" fill="{ac}"/>
<rect x="22" y="18" width="48" height="48" rx="4" fill="{V}" transform="rotate(-5 46 42)"/><text class="k" x="46" y="53" text-anchor="middle">{kanji}</text>
<text class="t" x="88" y="40">{esc(label)}</text><text class="l" x="89" y="61">{esc(sub)}</text><text class="ar" x="{W-34}" y="36">↗</text>
{sh}<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".7"/>'''
    return svg(W, H, body, css, fnt, f'{label}: {sub}')

def label(kanji, text, ac=GOLD):
    W, H = 420, 34
    fnt = fonts(Brush=kanji, Mono=text.upper())
    css = f'.k{{font-family:Brush;font-size:20px;fill:{V2}}}.t{{font-family:Mono;font-size:12px;fill:{ac};letter-spacing:3px}}'
    tw = width('Mono', text.upper(), 12) + 12 * .25 * len(text)
    x0 = (W - (tw + 34)) / 2
    body = (f'<path d="M10 17 H {x0-12:.0f}" stroke="{GOLD}" stroke-opacity=".35"/><path d="M{x0+tw+46:.0f} 17 H {W-10}" stroke="{GOLD}" stroke-opacity=".35"/>'
            f'<text class="k" x="{x0:.0f}" y="24">{kanji}</text><text class="t" x="{x0+30:.0f}" y="22">{esc(text.upper())}</text>')
    return svg(W, H, body, css, fnt, text)

# 7. divider: a gold line with a cloud knot in the middle ---------------------------------------------------------
def divider():
    W, H = 1200, 40
    css = f'.ln{{stroke-dasharray:540;stroke-dashoffset:540;animation:d 2s ease forwards}}@keyframes d{{to{{stroke-dashoffset:0}}}}.sp{{transform-box:fill-box;transform-origin:center;animation:sp 12s linear infinite}}@keyframes sp{{to{{transform:rotate(360deg)}}}}'
    body = (f'<path class="ln" d="M{W/2-40} 20 H 40" stroke="{GOLD}" stroke-opacity=".6"/><path class="ln" d="M{W/2+40} 20 H {W-40}" stroke="{GOLD}" stroke-opacity=".6"/>'
            f'<g class="sp"><circle cx="{W/2}" cy="20" r="11" fill="none" stroke="{GOLD}"/><path d="M{W/2-11} 20 a 5.5 5.5 0 0 1 11 0 a 5.5 5.5 0 0 0 11 0" fill="none" stroke="{GOLD}"/></g>'
            f'<circle cx="{W/2}" cy="20" r="3" fill="{V2}"/>')
    return svg(W, H, body, css)

# 8. footer: night waves under a red moon, またね ------------------------------------------------------------------
def footer():
    W, H = 1200, 200
    fnt = fonts(Brush='またね', Mono='THANKS FOR VISITING · ISAAC ALMEIDA')
    emb, ecss = embers(W, H, 14, 21, (GOLD, '#e98a5a'))
    css = f'''.w1{{animation:roll 18s linear infinite}}.w2{{animation:roll 12s linear infinite reverse}}.w3{{animation:roll 9s linear infinite}}
@keyframes roll{{to{{transform:translateX(-120px)}}}}.k{{font-family:Brush;font-size:40px;fill:{CREAM}}}.l{{font-family:Mono;font-size:11px;fill:{GOLD};letter-spacing:3px}}
.moon{{animation:hover 10s ease-in-out infinite}}@keyframes hover{{50%{{transform:translateY(-5px)}}}}{ecss}'''
    def wave(y, amp, col, cls, foam):
        d = f'M-120 {H} V {y}'
        for x in range(-120, W + 240, 120): d += f' Q {x+30} {y-amp} {x+60} {y} T {x+120} {y}'
        d += f' V {H} Z'
        fo = ''.join(f'<path d="M{x+18} {y-amp*.45:.0f} q 12 -10 24 0" stroke="{CREAM}" stroke-opacity=".7" fill="none"/><circle cx="{x+46}" cy="{y-amp*.25:.0f}" r="1.8" fill="{CREAM}" fill-opacity=".8"/>' for x in range(-120, W + 240, 120)) if foam else ''
        return f'<g class="{cls}"><path d="{d}" fill="{col}" stroke="{GOLD}" stroke-opacity=".35"/>{fo}</g>'
    body = f'''<defs><pattern id="ln" width="8" height="6" patternUnits="userSpaceOnUse"><rect width="8" height="4" fill="{V}"/><rect y="4" width="8" height="2" fill="#8f2a1c"/></pattern>
<radialGradient id="mg"><stop offset=".6" stop-color="{V}" stop-opacity=".35"/><stop offset="1" stop-color="{V}" stop-opacity="0"/></radialGradient><clipPath id="c"><rect width="{W}" height="{H}" rx="8"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{PANEL}"/>
<g class="moon"><circle cx="960" cy="92" r="96" fill="url(#mg)"/><circle cx="960" cy="92" r="58" fill="url(#ln)"/></g>{emb}
<text class="k" x="60" y="86">またね</text><text class="l" x="62" y="114">THANKS FOR VISITING · ISAAC ALMEIDA</text>
{wave(140, 24, '#1d2f4d', 'w1', True)}{wave(162, 20, '#16243c', 'w2', True)}{wave(184, 14, '#0f1a2c', 'w3', False)}</g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>'''
    return svg(W, H, body, css, fnt, 'Thanks for visiting')

if __name__ == '__main__':
    out = {'banner.svg': banner(), 'divider.svg': divider(),
           'h-about.svg': heading(1, '人', 'About'), 'about.svg': about(),
           'h-works.svg': heading(2, '作品', 'Works'), 'h-stack.svg': heading(3, '道具', 'Stack'),
           'h-journey.svg': heading(4, '歩み', 'Journey'), 'journey.svg': journey(),
           'h-activity.svg': heading(5, '足跡', 'Activity'),
           'c-email.svg': contact('信', 'Email', 'isaacreis.dev@gmail.com', V2),
           'c-github.svg': contact('庫', 'GitHub', 'github.com/Inwtn', GOLD),
           'c-linkedin.svg': contact('縁', 'LinkedIn', 'in/isaacalmeida-dev', '#7fa3c9'),
           'footer.svg': footer(),
           'l-back.svg': label('裏', 'Backend & APIs'), 'l-front.svg': label('表', 'Frontend & motion'), 'l-data.svg': label('智', 'Data, AI & tools')}
    for n, pid in enumerate(['recon', 'stream', 'lupa', 'mneme', 'sync', 'lab'], 1):
        out[f'card-{pid}.svg'] = card(next(x for x in C['projects'] if x['id'] == pid), n)
    for k, v in out.items(): open(os.path.join(OUT, k), 'w').write(v)
    print(' '.join(f'{k}:{len(v)//1024}K' for k, v in out.items()))

# ======================= additions: experience, certificates, live links, stack panel, wave footer =======================
ICONS = json.load(open(os.path.join(HERE, 'icons.json')))
EXP = [('SEP 2026 — PRESENT', 'Software engineer', '3D Lab', ['Internal ERP: full-stack features, API integrations, applied AI', 'JavaScript, PHP and Laravel, Python'], '技'),
       ('FEB 2025 — JUN 2026', 'Software developer', '', ['Java and Spring Boot services, REST APIs, process automation', 'Cash-flow integrations, event-driven microservices'], '工'),
       ('OCT 2020 — FEB 2025', 'Financial analyst', 'Benericks Cocktail Co', ['Cash flow, bank reconciliation, accounts payable and receivable', 'Automated recurring finance routines with spreadsheets'], '算')]
CERTS = [('学', 'Systems Analysis and Development', 'Newton Paiva / Wyden', '2025 — present', 'Degree in progress'),
         ('守', 'Google Cybersecurity', 'Google', '2026', 'Threats, Linux, SIEM / IDS, incident response'),
         ('盾', 'Started with Cybersecurity', 'IBM', '2026', 'Security concepts, encryption, malware, defense'),
         ('智', 'RAG with ChromaDB and LlamaIndex', 'Santander', '', 'Python, data analysis, AI applications')]

def experience():
    W = 1200; H = 96 + len(EXP) * 132
    allt = ''.join(a + b + c + ''.join(d) for a, b, c, d, _ in EXP)
    fnt = fonts(Mincho=allt, Body=allt, Mono=allt.upper() + '—', Brush=''.join(e[4] for e in EXP) + '歩み')
    css = [f'''.w{{font-family:Mono;font-size:11.5px;fill:{GOLD};letter-spacing:1.5px}}.h{{font-family:Mincho;font-size:25px;fill:{CREAM}}}
.at{{font-family:Body;font-size:17px;fill:{V2}}}.x{{font-family:Body;font-size:15.5px;fill:#c9bfae}}.k{{font-family:Brush;font-size:26px;fill:{CREAM}}}
.path{{stroke-dasharray:6 8;animation:flow 3s linear infinite}}@keyframes flow{{to{{stroke-dashoffset:-28}}}}
.row{{opacity:0;animation:row .8s ease forwards}}@keyframes row{{from{{opacity:0;transform:translateX(-12px)}}to{{opacity:1;transform:none}}}}
.halo{{animation:flick 3.2s ease-in-out infinite}}@keyframes flick{{0%,100%{{opacity:.95}}45%{{opacity:.5}}55%{{opacity:.85}}}}''']
    rows, y = '', 92
    for k, (when, role, at, bullets, kj) in enumerate(EXP):
        lx = 96
        rows += (f'<g class="row" style="animation-delay:{.3+k*.4:.2f}s">'
                 f'<circle class="halo" cx="{lx}" cy="{y}" r="34" fill="url(#lg)" style="animation-delay:-{k*.9:.1f}s"/>'
                 f'<path d="M{lx-15} {y-20} Q {lx-22} {y} {lx-15} {y+20} H {lx+15} Q {lx+22} {y} {lx+15} {y-20} Z" fill="{V}" stroke="#2a0d08" stroke-width="1.6"/>'
                 + ''.join(f'<path d="M{lx-19} {y-12+q*8} H {lx+19}" stroke="#2a0d08" stroke-opacity=".45"/>' for q in range(4)) +
                 f'<rect x="{lx-8}" y="{y-25}" width="16" height="5" fill="#2a0d08"/><rect x="{lx-8}" y="{y+20}" width="16" height="5" fill="#2a0d08"/>'
                 f'<text class="k" x="{lx}" y="{y+9}" text-anchor="middle" fill-opacity=".9">{kj}</text>'
                 f'<text class="w" x="160" y="{y-18}">{esc(when)}</text><text class="h" x="160" y="{y+12}">{esc(role)}</text>'
                 f'<text class="at" x="{160+width("Mincho", role, 25)+14:.0f}" y="{y+12}">{esc(at)}</text>'
                 + ''.join(f'<text class="x" x="160" y="{y+40+i*22}">— {esc(b)}</text>' for i, b in enumerate(bullets)) + '</g>')
        y += 132
    body = f'''<defs><radialGradient id="lg"><stop offset="0" stop-color="#ffb066" stop-opacity=".8"/><stop offset="1" stop-color="#ffb066" stop-opacity="0"/></radialGradient>
{seigaiha('sg', '#3b5b8c', '#101826', 16, .35)}<linearGradient id="vf" x1="0" x2="1"><stop offset=".4" stop-color="{PANEL}"/><stop offset="1" stop-color="{PANEL}" stop-opacity=".15"/></linearGradient></defs>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="url(#sg)"/><rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="url(#vf)"/>
<path class="path" d="M96 56 V {H-36}" stroke="{GOLD}" stroke-opacity=".45" stroke-width="1.5"/>
<text x="{W-74}" y="84" font-family="Brush" font-size="60" fill="{CREAM}" fill-opacity=".85" style="writing-mode:vertical-rl">歩み</text>
{rows}<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>{corners(W, H, GOLD, 12, .9)}'''
    return svg(W, H, body, ''.join(css), fnt, 'Experience: ' + '; '.join(f'{b}, {c} ({a})' for a, b, c, _, _ in EXP))

def certs():
    W, H = 1200, 300
    allt = ''.join(''.join(c) for c in CERTS) + 'Languages Portuguese native English B2 writing B1'
    fnt = fonts(Mincho=allt, Body=allt, Mono=allt.upper() + '·—', Brush=''.join(c[0] for c in CERTS) + '言')
    css = f'''.k{{font-family:Brush;font-size:30px;fill:{CREAM}}}.t{{font-family:Mincho;font-size:18px;fill:{CREAM}}}.o{{font-family:Mono;font-size:11px;fill:{GOLD};letter-spacing:1.5px}}
.d{{font-family:Body;font-size:13.5px;fill:#bfb5a4}}.lg{{font-family:Mono;font-size:12px;fill:{CREAM};letter-spacing:2px}}
.cd{{opacity:0;animation:up .7s ease forwards}}@keyframes up{{from{{opacity:0;transform:translateY(10px)}}to{{opacity:1;transform:none}}}}
.seal{{transform-box:fill-box;transform-origin:center;animation:sw 6s ease-in-out infinite}}@keyframes sw{{50%{{transform:rotate(-6deg)}}}}'''
    cw, gap, x0 = 270, 16, 30
    cards = ''
    for i, (kj, title, org, when, desc) in enumerate(CERTS):
        x = x0 + i * (cw + gap)
        tl = wrap('Mincho', title, 18, cw - 40)[:2]; dl = wrap('Body', desc, 13.5, cw - 40)[:2]
        cards += (f'<g class="cd" style="animation-delay:{.2+i*.18:.2f}s"><rect x="{x}" y="28" width="{cw}" height="196" rx="6" fill="{PANEL2}" stroke="{GOLD2}" stroke-opacity=".6"/>'
                  f'<g class="seal" style="animation-delay:-{i}s"><rect x="{x+18}" y="46" width="42" height="42" rx="4" fill="{V}"/><text class="k" x="{x+39}" y="77" text-anchor="middle">{kj}</text></g>'
                  f'<text class="o" x="{x+72}" y="62">{esc(org.upper())}</text><text class="o" x="{x+72}" y="80" fill-opacity=".7">{esc(when.upper())}</text>'
                  + ''.join(f'<text class="t" x="{x+20}" y="{120+j*23}">{esc(l)}</text>' for j, l in enumerate(tl))
                  + ''.join(f'<text class="d" x="{x+20}" y="{176+len(tl)*0+j*19}">{esc(l)}</text>' for j, l in enumerate(dl)) + '</g>')
    langs = [('PORTUGUESE', 'NATIVE', 1.0), ('ENGLISH', 'B2', .72), ('WRITING', 'B1', .55)]
    lx, lang = 140, ''
    for name, lvl, f in langs:
        lang += (f'<text class="lg" x="{lx}" y="266">{name} · {lvl}</text><rect x="{lx}" y="274" width="200" height="3" rx="1.5" fill="{GOLD}" fill-opacity=".2"/>'
                 f'<rect class="bar" x="{lx}" y="274" width="{200*f:.0f}" height="3" rx="1.5" fill="{V2}"/>')
        lx += 330
    body = f'''<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{PANEL}"/>{cards}
<rect x="30" y="248" width="34" height="34" rx="4" fill="{V}"/><text class="k" x="47" y="274" text-anchor="middle" font-size="24">言</text>{lang}
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>'''
    return svg(W, H, body, css, fnt, 'Education and certifications: ' + '; '.join(f'{c[1]}, {c[2]}' for c in CERTS) + '. Languages: Portuguese native, English B2, writing B1.')

def live(kanji, label, sub, ac):
    return contact(kanji, label, sub, ac)

def stack_panel():
    groups = [('裏', 'Backend & APIs', ['java', 'spring', 'php', 'laravel', 'python', 'node', 'csharp']),
              ('表', 'Frontend & motion', ['ts', 'react', 'next', 'three', 'github']),
              ('智', 'Data, AI & tools', ['pg', 'mysql', 'docker', 'git', 'linux', 'vercel', 'claude'])]
    extra = ['LLMs', 'RAG', 'AI agents', 'SIEM / IDS', 'Threat detection']
    W = 1200; tile = 92; H = 60 + len(groups) * 150 + 70
    names = ''.join(ICONS[k]['title'] for _, _, ks in groups for k in ks if ICONS.get(k))
    fnt = fonts(Brush=''.join(g[0] for g in groups) + '技', Mono=''.join(g[1] for g in groups).upper() + names + ''.join(extra).upper() + '/')
    css = f'''.g{{font-family:Mono;font-size:12px;fill:{GOLD};letter-spacing:3px}}.k{{font-family:Brush;font-size:22px;fill:{V2}}}.n{{font-family:Mono;font-size:10px;fill:{MUTED}}}
.ch{{font-family:Mono;font-size:11.5px;fill:{CREAM};letter-spacing:1px}}
.t{{opacity:0;animation:pop .5s cubic-bezier(.3,1.5,.5,1) forwards}}@keyframes pop{{from{{opacity:0;transform:translateY(8px) scale(.9)}}to{{opacity:1;transform:none}}}}
.ic{{transform-box:fill-box;transform-origin:center;animation:float 5s ease-in-out infinite}}@keyframes float{{50%{{transform:translateY(-3px)}}}}'''
    out, y, d = '', 52, 0
    for gk, gname, keys in groups:
        lw = width("Mono", gname.upper(), 12) + 3 * len(gname) + 32
        lx = (W - lw) / 2
        out += (f'<path d="M60 {y-2} H {lx-18:.0f}" stroke="{GOLD}" stroke-opacity=".25"/><path d="M{lx+lw+18:.0f} {y-2} H {W-60}" stroke="{GOLD}" stroke-opacity=".25"/>'
                f'<text class="k" x="{lx:.0f}" y="{y+6}">{gk}</text><text class="g" x="{lx+32:.0f}" y="{y+2}">{esc(gname.upper())}</text>')
        n_ = len([k for k in keys if ICONS.get(k)]); x = (W - (n_ * tile + (n_ - 1) * 14)) / 2
        for k in keys:
            ic = ICONS.get(k)
            if not ic: continue
            col = CREAM if d % 3 else '#e9d9b4'   # monochrome, like gold-leaf stamps
            out += (f'<g class="t" style="animation-delay:{.1+d*.05:.2f}s"><rect x="{x}" y="{y+20}" width="{tile}" height="{tile}" rx="8" fill="{PANEL2}" stroke="{GOLD2}" stroke-opacity=".55"/>'
                    f'<g class="ic" style="animation-delay:-{d*.4:.1f}s"><g transform="translate({x+tile/2-18} {y+20+16}) scale(1.5)"><path d="{ic["path"]}" fill="{col}"/></g></g>'
                    f'<text class="n" x="{x+tile/2}" y="{y+20+tile-12}" text-anchor="middle">{esc(ic["title"][:13])}</text></g>')
            x += tile + 14; d += 1
        y += 150
    lw = width('Mono', 'AI · AUTOMATION · SECURITY', 12) + 3 * 26 + 32; lx = (W - lw) / 2
    out += (f'<path d="M60 {y-2} H {lx-18:.0f}" stroke="{GOLD}" stroke-opacity=".25"/><path d="M{lx+lw+18:.0f} {y-2} H {W-60}" stroke="{GOLD}" stroke-opacity=".25"/>'
            f'<text class="k" x="{lx:.0f}" y="{y+6}">技</text><text class="g" x="{lx+32:.0f}" y="{y+2}">AI · AUTOMATION · SECURITY</text>')
    ws = [width('Mono', e.upper(), 11.5) + len(e) + 30 for e in extra]; x = (W - (sum(ws) + 10 * (len(ws) - 1))) / 2
    for e in extra:
        w = width('Mono', e.upper(), 11.5) + len(e) * 1 + 30
        out += f'<rect x="{x}" y="{y+18}" width="{w:.0f}" height="30" rx="15" fill="none" stroke="{V2}" stroke-opacity=".7"/><text class="ch" x="{x+15}" y="{y+38}">{esc(e.upper())}</text>'
        x += w + 10
    body = f'''<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{PANEL}"/>{out}
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>{corners(W, H, GOLD, 12, .9)}'''
    return svg(W, H, body, css, fnt, 'Stack: Java, Spring Boot, PHP, Laravel, Python, Node.js, .NET, TypeScript, React, Next.js, Three.js, GSAP, PostgreSQL, MySQL, Docker, Git, Linux, Vercel, Claude; LLMs, RAG, AI agents, SIEM/IDS, threat detection')

def footer_wave():
    """Hokusai's Great Wave (1831, public domain) rolling in from the right, a red moon, またね"""
    W, H = 1200, 300
    fnt = fonts(Brush='またね', Mono='THANKS FOR VISITING · ISAAC ALMEIDA', Mincho='See you around.')
    pet, pcss = petals(W, H, 12, 41)
    css = f'''.k{{font-family:Brush;font-size:54px;fill:{CREAM}}}.l{{font-family:Mono;font-size:11px;fill:{GOLD};letter-spacing:3px}}.s{{font-family:Mincho;font-size:20px;fill:#cfc5b4}}
.wave{{transform-origin:70% 100%;animation:surge 9s ease-in-out infinite}}@keyframes surge{{50%{{transform:scale(1.025) translateX(-6px)}}}}
.moon{{animation:hov 10s ease-in-out infinite}}@keyframes hov{{50%{{transform:translateY(-4px)}}}}
.kas1{{animation:kas 14s ease-in-out infinite alternate}}.kas2{{animation:kas 18s ease-in-out infinite alternate-reverse}}@keyframes kas{{from{{transform:translateX(-22px)}}to{{transform:translateX(22px)}}}}
.flock{{animation:fly 24s linear infinite}}@keyframes fly{{from{{transform:translate(170px,70px)}}to{{transform:translate(1260px,20px)}}}}
.wg{{transform-box:fill-box;transform-origin:0% 100%;animation:flap 1.3s ease-in-out infinite}}.wl{{transform-origin:0% 0%;animation-delay:-.65s}}@keyframes flap{{50%{{transform:scaleY(.3)}}}}
.foam{{animation:foam linear infinite;opacity:0}}@keyframes foam{{0%{{opacity:0;transform:translate(0,0)}}20%{{opacity:.9}}100%{{opacity:0;transform:translate(-40px,-30px)}}}}{pcss}'''
    r = random.Random(8)
    foam = ''.join(f'<circle class="foam" cx="{r.uniform(620,1000):.0f}" cy="{r.uniform(90,200):.0f}" r="{r.uniform(1,2.6):.1f}" fill="{CREAM}" style="animation-duration:{r.uniform(3,6):.1f}s;animation-delay:-{r.uniform(0,6):.1f}s"/>' for _ in range(26))
    body = f'''<defs><linearGradient id="fl" x1="0" x2="1"><stop offset=".3" stop-color="{PANEL}"/><stop offset=".47" stop-color="{PANEL}" stop-opacity=".0"/></linearGradient>
<linearGradient id="ft" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{PANEL}" stop-opacity=".7"/><stop offset=".3" stop-color="{PANEL}" stop-opacity="0"/></linearGradient>
<pattern id="ln" width="8" height="6" patternUnits="userSpaceOnUse"><rect width="8" height="4" fill="{V}"/><rect y="4" width="8" height="2" fill="#8f2a1c"/></pattern>
<radialGradient id="mg"><stop offset=".6" stop-color="{V}" stop-opacity=".35"/><stop offset="1" stop-color="#e0533c" stop-opacity="0"/></radialGradient>
<radialGradient id="sunG" cx=".42" cy=".38" r=".7"><stop offset="0" stop-color="#e8613f"/><stop offset=".65" stop-color="#c63d28"/><stop offset="1" stop-color="#8f2618"/></radialGradient>
<pattern id="sunL" width="6" height="5" patternUnits="userSpaceOnUse"><rect width="6" height="1.3" fill="#5c160c"/></pattern>
<filter id="rough" x="-10%" y="-10%" width="120%" height="120%"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="11" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.5"/>
<feComponentTransfer><feFuncA type="linear" slope="1"/></feComponentTransfer></filter>
<clipPath id="c"><rect width="{W}" height="{H}" rx="8"/></clipPath></defs>
<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{PANEL}"/>
<g class="wave"><image href="{img64(os.path.join(HERE, 'art/greatwave.jpg'), q=86)}" x="340" y="-40" width="860" height="420" preserveAspectRatio="xMinYMid slice"/></g>
<rect width="{W}" height="{H}" fill="url(#fl)"/><rect width="{W}" height="{H}" fill="url(#ft)"/>
{foam}{pet}
<g class="moon"><circle cx="282" cy="108" r="70" fill="url(#mg)"/><circle cx="282" cy="108" r="42" fill="url(#ln)"/></g>
<text class="k" x="60" y="132">またね</text><text class="s" x="62" y="172">See you around.</text><text class="l" x="62" y="206">THANKS FOR VISITING · ISAAC ALMEIDA</text></g>
<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>{corners(W, H, GOLD, 12, .9)}'''
    return svg(W, H, body, css, fnt, 'またね, thanks for visiting')

def note():
    """the paragraph about me and the `now:` block, as a card"""
    W = 1200
    para = ("I'm a **software engineer at 3D Lab**, building modules of the internal **ERP**, API integrations and automation with **generative AI**. "
            "Before code I spent four years in **financial operations**, closing the month and reconciling accounts, and that is still how I work: "
            "**understand the process before the first line**. It shows in the projects below, from a **bank reconciliation engine** to a "
            "**financial research platform**, and in my **portfolio**, a film in fifteen shots.")
    now = [('building', 'internal ERP modules at 3D Lab'), ('shipping', 'a portfolio that plays like a film (three.js, GLSL, GSAP)'), ('studying', 'Systems Analysis and Development, RAG, multi-step agents')]
    toks, b = [], False
    for part in para.split('**'):
        for w in part.split(): toks.append((w, b))
        b = not b
    lines, cur, cw, maxw, sz = [], [], 0, 1060, 18.5
    for w, bold in toks:
        ww = width('Body', w + ' ', sz)
        if cw + ww > maxw and cur: lines.append(cur); cur, cw = [], 0
        cur.append((w, bold)); cw += ww
    lines.append(cur)
    H = 70 + len(lines) * 32 + 40 + 44 + len(now) * 28 + 40
    alltxt = para.replace('**', '') + ''.join(a + b for a, b in now) + 'now:'
    fnt = fonts(Body=alltxt, Mono=alltxt, Brush='今')
    css = f'''.p{{font-family:Body;font-size:{sz}px;fill:#d8cebd}}.bd{{fill:{GOLD};font-weight:700}}.m{{font-family:Mono;font-size:14.5px}}
.kk{{fill:#e98a5a}}.vv{{fill:#cfe3c4}}.rw{{opacity:0;animation:rw .6s ease forwards}}@keyframes rw{{from{{opacity:0;transform:translateX(-8px)}}to{{opacity:1;transform:none}}}}
.k{{font-family:Brush;font-size:28px;fill:{CREAM}}}.cur{{animation:blink 1s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}'''
    y, txt = 70, ''
    for ln in lines:
        spans = ''
        for j, (w, bo) in enumerate(ln):
            nxt = ln[j + 1][0] if j + 1 < len(ln) else ''
            sp = '' if nxt[:1] in ',.:;' else ' '
            spans += f'<tspan class="{"bd" if bo else ""}">{esc(w)}{sp}</tspan>'
        txt += f'<text class="p" x="70" y="{y}">{spans}</text>'; y += 32
    y += 24
    bx, bw = 70, W - 140; bh = 44 + len(now) * 28 + 10
    block = f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" rx="6" fill="#0b0a09" stroke="{GOLD2}" stroke-opacity=".5"/>'
    block += f'<rect x="{bx+bw-56}" y="{y+12}" width="40" height="40" rx="4" fill="{V}"/><text class="k" x="{bx+bw-36}" y="{y+41}" text-anchor="middle">今</text>'
    block += f'<text class="m kk" x="{bx+24}" y="{y+32}">now:</text>'
    for i, (k, v) in enumerate(now):
        block += f'<g class="rw" style="animation-delay:{.4+i*.35:.2f}s"><text class="m" x="{bx+48}" y="{y+62+i*28}"><tspan class="kk">{k}:</tspan><tspan class="vv" x="{bx+160}">{esc(v)}</tspan></text></g>'
    block += f'<rect class="cur" x="{bx+48}" y="{y+52+len(now)*28}" width="9" height="16" fill="{CREAM}"/>'
    body = f'''<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="{PANEL}"/><rect x="1" y="1" width="4" height="{H-2}" rx="2" fill="{V}"/>
{txt}{block}<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="8" fill="none" stroke="{GOLD2}" stroke-opacity=".75"/>{corners(W, H, GOLD, 12, .9)}'''
    return svg(W, H, body, css, fnt, para.replace('**', ''))

if __name__ == '__main__':
    more = {'note.svg': note(),'experience.svg': experience(), 'certs.svg': certs(), 'stack.svg': stack_panel(), 'footer.svg': footer_wave(),
            'h-certs.svg': heading(5, '証', 'Education & certificates'), 'h-activity.svg': heading(6, '足跡', 'Activity'),
            'live-portfolio.svg': live('画', 'Portfolio', 'isaac-reis.vercel.app', V2),
            'live-streamhub.svg': live('映', 'StreamHub live', 'streamhub-inwtn.onrender.com', '#e98a5a'),
            'live-mneme.svg': live('記', 'MNEME live', 'mneme-1b8.pages.dev', '#7fa3c9')}
    for k, v in more.items(): open(os.path.join(OUT, k), 'w').write(v)
    print(' '.join(f'{k}:{len(v)//1024}K' for k, v in more.items()))
