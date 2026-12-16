#!/usr/bin/env python3
"""Build the curated public WizeCosm site (GitHub Pages) from this vault.

Usage:  pip install markdown pillow shapely && python3 scripts/build_site.py
Output: site/  (published by .github/workflows/pages.yml)

Curated subset only: Univers, Géographie, TimeLine (synthesis), Personnages,
developed Arcs versions, Novels + interactive map (map-data/raw -> site/map/).
Dark fantasy (MMORPG) presentation, relative links (works under the
/WizeCosm/ Pages subpath and locally).
"""
import os, re, sys, shutil, hashlib, subprocess, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "site")
try:
    import markdown
except ImportError:
    sys.exit("markdown package required: pip install markdown")

EXCLUDE_NAMES = {"Fiche Personnage - Anne.md", "Fiche Personnage - Prêtre Flageol.md",
                 "0000 - Personnage_template.md"}
INCLUDE_ROOTS = ["00 - Univers", "000 - Core Axes", "01 - Géographie", "03 - Personnages"]
INCLUDE_FILES = [
    "02 - TimeLine/Globale TimeLine.md", "02 - TimeLine/02 - TimeLine Home.md",
    "04 - Arcs/00 - Preface/Préface - Souvenirs d’un dieu bâtisseur.md",
    "04 - Arcs/01 - Phase 1/Phase 1 - les Séquelles de la guerre.md",
    "04 - Arcs/02 - Phase 2/Phase 2 - Mia.md",
    "04 - Arcs/03 - Phase 3/Phase 3 - La pluie d'étoiles.md",
    "04 - Arcs/04 - Phase 4/Phase 4 - L'équipage.md",
    "04 - Arcs/05 - Arc 1/PART 01/Partie 1 - La traversée.md",
    "04 - Arcs/05 - Arc 1/PART 02/Partie 2 - la découverte des îles.md",
    "04 - Arcs/05 - Arc 1/PART 03/Partie 3 - Rencontre équipages Yamés ¦ Gamé.md",
    "04 - Arcs/05 - Arc 1/Partie 4 - Entrée en scène de Plénitude.md",
    "04 - Arcs/05 - Arc 1/Partie 5 - Combat au sommet.md",
    "08 - Novels/Rivales - ideas.md",
]
CHARACTERS = [("Hank", "Hank.jpg"), ("Bhaus", "Bhaus.jpg"), ("Paléisto", "Paléisto.jpg"),
              ("Öko", "Öko.jpg"), ("Pietro", "Pietro.jpg"), ("Toël", "Toël.jpg"),
              ("Atriak", "Atriak.jpg"), ("Jeanne", "Jeanne.jpg"), ("Liséa", "Liséa.jpg")]

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@400;600;800&family=Alegreya:ital,wght@0,400;0,500;0,700;1,400&display=swap" rel="stylesheet">')

# Design system v2 (2026-12-15) — see scripts/UI-REDESIGN-2026-12-15.md.
# Foundation: scarce imperial gold on cosmic charcoal. BG3: bronze rules that
# fade, stepped panels, ember glow only on hover/focus. MMO codex: search +
# counts + chips. LOTR: map-first homepage, primer before encyclopedia.
CSS = """
:root{--ink:#e8c87a;--sea:#7fd4ff;--gold:#b5893c;--gold2:#e8c87a;--gold-dim:#6b5320;--paper:#0a0e17;--void:#06090f;--dark:#070b14;--mut:#9aa3b5;--panel:#111a2b;--panel2:#0e1626;--line:#33415e;--ember:#ff5a3c;--sans:system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;--serif:'Alegreya',Georgia,serif;--disp:'Cinzel',Georgia,serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;font-family:var(--serif);background:radial-gradient(1100px 520px at 50% -8%,#14243f 0%,transparent 60%),linear-gradient(180deg,#0d1526 0,var(--paper) 340px);background-color:var(--paper);color:#d5dce8;line-height:1.65}
body::before{content:"";position:fixed;inset:0;pointer-events:none;opacity:.05;z-index:0;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence baseFrequency='0.9' numOctaves='2'/%3E%3C/filter%3E%3Crect width='140' height='140' filter='url(%23n)' opacity='0.55'/%3E%3C/svg%3E")}
body>*{position:relative;z-index:1}
:focus-visible{outline:2px solid var(--gold2);outline-offset:2px;border-radius:4px}
.skiplink{position:absolute;left:-999px;top:0;background:var(--gold2);color:#171106!important;padding:.5em 1em;font-family:var(--sans);font-weight:700;z-index:200}
.skiplink:focus{left:.5em;top:.5em}
#progress{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,var(--gold),var(--gold2));z-index:100;box-shadow:0 0 8px rgba(232,200,122,.7)}
header.site{background:rgba(7,11,20,.88);backdrop-filter:blur(10px);border-bottom:1px solid var(--gold-dim);box-shadow:0 2px 18px rgba(0,0,0,.6);color:#f3ead8;padding:.55em 1.2em;display:flex;gap:1em;align-items:center;position:sticky;top:0;z-index:50}
header.site a{color:#d8dee9;text-decoration:none;font-family:var(--sans);font-size:.92em;padding:.2em .1em}
header.site .brand{font-family:var(--disp);font-weight:800;font-size:1.25em;color:var(--gold2);letter-spacing:.08em;display:flex;align-items:center;gap:.5em}
header.site .brand img{height:42px;width:42px;border-radius:50%;border:2px solid var(--gold);box-shadow:0 0 10px rgba(232,200,122,.45)}
header.site nav{display:flex;gap:1em;margin-left:auto;flex-wrap:nowrap;overflow-x:auto;scrollbar-width:none}
header.site nav::-webkit-scrollbar{display:none}
header.site nav a{white-space:nowrap}
header.site a:hover{color:var(--gold2)}
header.site nav a[aria-current="page"]{color:var(--gold2);box-shadow:inset 0 -2px 0 var(--gold2)}
main{max-width:1020px;margin:0 auto;padding:1.2em 1.2em 3em}
.eyebrow{font-family:var(--sans);font-size:.72em;font-weight:700;letter-spacing:.28em;text-transform:uppercase;color:var(--gold);margin:0 0 .4em}
h1{font-family:var(--disp);font-size:2.15em;color:var(--gold2);letter-spacing:.03em;border-bottom:1px solid transparent;padding-bottom:.3em;text-shadow:0 2px 10px rgba(0,0,0,.5);background:linear-gradient(90deg,transparent,var(--gold-dim),transparent) bottom/100% 1px no-repeat}
h2{font-family:var(--disp);color:var(--gold2);margin-top:1.7em;letter-spacing:.02em}
h3{font-family:var(--disp);color:#d8c9a3}
article.entry>p:first-of-type::first-letter{font-family:var(--disp);font-size:2.6em;line-height:1;color:var(--gold2);float:left;padding:.08em .12em 0 0}
a{color:var(--sea)} a:hover{color:var(--gold2)}
.crumbs{font-family:var(--sans);font-size:.82em;color:var(--mut);margin:.2em 0 1em}
.crumbs a{color:var(--mut);text-decoration:none}.crumbs a:hover{color:var(--gold2)}
.crumbs .sep{margin:0 .45em;color:var(--gold-dim)}
table{border-collapse:collapse;background:var(--panel2);color:#d5dce8}
td,th{border:1px solid var(--line);padding:.42em .7em}
th{background:#16283f;color:var(--gold2);font-family:var(--disp);font-size:.92em}
tr:nth-child(even) td{background:#101827}
pre{background:#0d1420;border:1px solid var(--line);color:#bfe3ff;padding:1em;overflow:auto;border-radius:8px}
code{background:#0d1420;color:#9fd8ff;padding:.1em .35em;border-radius:4px}
img{max-width:100%}
.prop{background:#2a2110;border:1px solid var(--gold);color:#f3d9a0;padding:.7em 1em;border-radius:8px;font-size:.94em;font-family:var(--sans);box-shadow:0 0 12px rgba(181,137,60,.25)}
.toc{background:var(--panel2);border:1px solid #4a3a1a;border-radius:10px;padding:.6em 1.2em;margin:0 0 1.4em;font-family:var(--sans);font-size:.92em}
.toc summary{font-family:var(--disp);color:var(--gold2);letter-spacing:.06em;cursor:pointer;padding:.3em 0}
.toc ul{margin:.4em 0 .6em;padding-left:1.2em}
.toc li{margin:.18em 0}.toc a{color:#c9d4e6;text-decoration:none}.toc a:hover{color:var(--gold2)}
.toc .lvl3{margin-left:1.2em;font-size:.94em}
.prevnext{display:flex;justify-content:space-between;gap:1em;margin-top:2.4em;font-family:var(--sans);font-size:.92em}
.prevnext a{border:1px solid #4a3a1a;border-radius:10px;padding:.7em 1em;background:var(--panel2);text-decoration:none;max-width:48%}
.prevnext .pn-lab{display:block;font-size:.72em;letter-spacing:.14em;text-transform:uppercase;color:var(--mut)}
.hero{position:relative;border-radius:14px;overflow:hidden;margin:-.4em 0 1.2em;border:1px solid var(--gold-dim);box-shadow:0 14px 50px rgba(0,0,0,.75)}
.hero>img{width:100%;height:400px;object-fit:cover;display:block;filter:brightness(.8) saturate(1.08)}
#embers{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.hero .cap{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(transparent,rgba(5,8,16,.94) 55%);color:#f7efdc;padding:3.4em 1.4em 1.2em}
.hero .caprow{display:flex;gap:1.2em;align-items:flex-end}
.hero .cap img.mark{height:104px;width:104px;border-radius:50%;border:2px solid var(--gold);box-shadow:0 0 26px rgba(232,200,122,.5);background:#0a0e17;flex:none}
.hero .cap h1{color:#f7efdc;border:none;background:none;margin:0;font-size:2.9em;text-shadow:0 2px 14px #000;padding-bottom:0}
.hero .cap p{margin:.35em 0 .9em;max-width:660px;color:#e8e2d2;font-size:1.08em}
.hero .kicker{font-family:var(--sans);font-size:.72em;font-weight:700;letter-spacing:.3em;text-transform:uppercase;color:var(--gold2);margin:0}
.btnrow{display:flex;gap:.8em;flex-wrap:wrap}
.btn{display:inline-block;background:linear-gradient(180deg,#e2c06a,#a67c2e);color:#171106!important;padding:.6em 1.3em;text-decoration:none;font-family:var(--sans);font-weight:700;box-shadow:0 2px 12px rgba(0,0,0,.55);clip-path:polygon(10px 0,calc(100% - 10px) 0,100% 50%,calc(100% - 10px) 100%,10px 100%,0 50%)}
.btn:hover{filter:brightness(1.14)}
.btn.ghost{background:rgba(10,14,23,.72);color:var(--gold2)!important;border:1px solid var(--gold);clip-path:none;border-radius:24px}
.statstrip{display:flex;gap:2.2em;flex-wrap:wrap;justify-content:center;text-align:center;margin:0 0 1.6em;padding:1em .5em;border-top:1px solid transparent;border-bottom:1px solid transparent;background:linear-gradient(90deg,transparent,var(--gold-dim),transparent) top/100% 1px no-repeat,linear-gradient(90deg,transparent,var(--gold-dim),transparent) bottom/100% 1px no-repeat}
.statstrip .n{font-family:var(--disp);font-size:1.7em;color:var(--gold2);display:block;line-height:1.1}
.statstrip .l{font-family:var(--sans);font-size:.74em;letter-spacing:.16em;text-transform:uppercase;color:var(--mut)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:1em;margin:1em 0}
.card{position:relative;background:linear-gradient(160deg,#141e33,var(--panel2));border:1px solid #4a3a1a;border-radius:10px;padding:1.1em;text-decoration:none;color:inherit;display:block;transition:transform .18s,box-shadow .18s,border-color .18s;overflow:hidden}
.card::before,.card::after{content:"◆";position:absolute;font-size:8px;color:var(--gold);opacity:.8}
.card::before{top:7px;left:9px}.card::after{bottom:7px;right:9px}
.card:hover{box-shadow:0 0 0 1px rgba(232,200,122,.25),0 10px 28px rgba(0,0,0,.55),0 0 22px rgba(232,200,122,.16);border-color:var(--gold);transform:translateY(-2px)}
.card h3{margin:.25em 0 .3em;color:var(--gold2)}
.card .count{font-family:var(--sans);font-size:.78em;color:var(--mut)}
.card .blurb{font-size:.95em;color:#bcc7da;margin:.2em 0 .5em}
.card .go{font-family:var(--sans);font-size:.82em;color:var(--sea)}
.card .icon{font-size:1.5em;color:var(--gold2);line-height:1}
.card img{width:100%;height:190px;object-fit:cover;object-position:top center;border-radius:6px;background:#16283f;border:1px solid var(--line);transition:transform .35s}
.card:hover img{transform:scale(1.03)}
.chip{display:inline-block;font-family:var(--sans);font-size:.74em;font-weight:700;letter-spacing:.05em;border:1px solid var(--gold-dim);color:var(--gold2);border-radius:20px;padding:.12em .65em;margin:.15em .3em .15em 0;background:rgba(181,137,60,.1)}
.chip.cyan{border-color:#2b6ea8;color:#9fd8ff;background:rgba(47,110,168,.12)}
.chip.red{border-color:#8a3524;color:#ffb09c;background:rgba(255,90,60,.1)}
.pillars{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:1em;margin:1em 0}
.pillar{background:linear-gradient(165deg,#131e33,var(--panel2));border:1px solid #4a3a1a;border-radius:10px;padding:1.2em}
.pillar h3{margin:.3em 0 .4em}
.pillar p{margin:.3em 0 .7em;color:#c3cedf}
.storystrip{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(230px,280px);gap:1em;overflow-x:auto;padding:.4em .2em 1em;scroll-snap-type:x mandatory}
.storystrip .card{scroll-snap-align:start}
.storystrip .phase{font-family:var(--sans);font-size:.72em;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:var(--gold)}
details.tech{background:var(--panel2);border:1px solid var(--line);border-radius:10px;padding:.8em 1.2em;margin:1.4em 0}
details.tech summary{font-family:var(--disp);color:var(--gold2);cursor:pointer;letter-spacing:.04em}
details.tech h1{font-size:1.35em}details.tech h2{font-size:1.15em}
.searchbar{position:sticky;top:60px;background:rgba(10,14,23,.94);backdrop-filter:blur(8px);padding:.6em 0;z-index:40}
.searchbar input{width:100%;font-size:1.05em;padding:.6em 1em;border:1.5px solid var(--gold);border-radius:24px;background:var(--panel2);color:#e8e2d2;font-family:var(--serif)}
.sectchips{display:flex;gap:.45em;flex-wrap:wrap;margin:.55em 0 .2em;font-family:var(--sans)}
.sectchips button{font:inherit;font-size:.82em;padding:.3em .9em;border-radius:18px;border:1px solid #4a3a1a;background:#16283f;color:#d8dee9;cursor:pointer}
.sectchips button.active{background:linear-gradient(180deg,#d9b45b,#a67c2e);color:#171106;font-weight:700;border-color:#a67c2e}
#search-meta{font-family:var(--sans);font-size:.82em;color:var(--mut);margin:.3em 0 0}
#search-meta kbd{border:1px solid var(--line);border-radius:4px;padding:0 .35em;background:#0d1420}
#page-index{list-style:none;padding:0}
#page-index li{padding:.3em .2em;border-bottom:1px dotted var(--line)}
#page-index li:hover{background:rgba(181,137,60,.06)}
#page-index .sec{font-family:var(--sans);font-size:.75em;color:var(--mut);text-transform:uppercase;letter-spacing:.06em;margin-left:.6em}
footer{border-top:1px solid var(--gold-dim);padding:1.4em;font-family:var(--sans);font-size:.85em;color:var(--mut);text-align:center;background:var(--dark)}
footer nav{display:flex;gap:1.1em;justify-content:center;flex-wrap:wrap;margin-bottom:.6em}
footer a{color:var(--mut)}footer a:hover{color:var(--gold2)}
blockquote{border-left:3px solid var(--gold);margin-left:0;padding:.4em 1em;color:#cbbfa5;background:rgba(181,137,60,.07);font-style:italic}
hr{border:none;height:1px;background:linear-gradient(90deg,transparent,var(--gold-dim),transparent)}
@media (max-width:680px){.hero>img{height:320px}.hero .cap h1{font-size:2.1em}.hero .cap img.mark{display:none}header.site{padding:.5em .8em}main{padding:1em .9em 2.4em}.cards{grid-template-columns:1fr}.prevnext{flex-direction:column}.prevnext a{max-width:none}}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}*,*::before,*::after{transition:none!important;animation:none!important}}
"""

# Section blurbs/icons for homepage cards (short, orienting — not canon data).
SECTION_INFO = {
    "00 - Univers": ("✦", "Cosm, races, factions, cultes, mythologie et artefacts."),
    "000 - Core Axes": ("◉", "Pitch, fils rouges et valeurs fondatrices du récit."),
    "01 - Géographie": ("⬢", "Continents, pays et capitales — le monde avant les routes."),
    "02 - TimeLine": ("◷", "La chronologie globale, des origines à la pluie d'étoiles."),
    "03 - Personnages": ("◆", "Cosmers, Yamés, Gamés et figures de Plénitude."),
    "04 - Arcs": ("☰", "Le récit : préface, phases et premier arc."),
    "08 - Novels": ("✒", "Projets de romans dérivés de l'univers."),
}

def meta_desc(md_text, limit=165):
    t = re.sub(r'!\[\[[^\]]*\]\]', ' ', md_text)
    t = re.sub(r'\[\[([^\]|]+)(?:\|([^\]]*))?\]\]', lambda m: m.group(2) or m.group(1), t)
    t = re.sub(r'!\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = re.sub(r'[#>*_`~|-]{1,}', ' ', t)
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'\s+([.,;:!?])', r'\1', t)
    return (t[:limit].rsplit(' ', 1)[0] + '…') if len(t) > limit else t

def esc_attr(s):
    return (s or '').replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')

def meta_tags(title, desc, img_url=None):
    d = esc_attr(desc); t = esc_attr(title)
    og = (f'<meta property="og:image" content="{esc_attr(img_url)}">' if img_url else '')
    return (f'<meta name="description" content="{d}"><meta name="theme-color" content="#070b14">'
            f'<meta property="og:type" content="website"><meta property="og:title" content="{t} — WizeCosm">'
            f'<meta property="og:description" content="{d}">{og}'
            f'<meta name="twitter:card" content="summary_large_image">')

PAGE_SCRIPTS = """
<script>
(function(){var p=document.getElementById('progress');if(!p)return;addEventListener('scroll',function(){var h=document.documentElement;p.style.width=(h.scrollTop/(h.scrollHeight-h.clientHeight||1)*100)+'%'},{passive:true});})();
</script>"""

def nav_html(depth, current=None):
    p = "../" * depth if depth else "./"
    links = [("00%20-%20Univers/00%20-%20Univers%20HOME.html", "Univers", "00 - Univers"),
             ("01%20-%20G%C3%A9ographie/01%20-%20G%C3%A9ographie%20HOME.html", "Géographie", "01 - Géographie"),
             ("03%20-%20Personnages/03%20-%20Personnages%20HOME.html", "Personnages", "03 - Personnages"),
             ("04%20-%20Arcs/04%20-%20Arcs%20HOME.html", "Arcs", "04 - Arcs"),
             ("02%20-%20TimeLine/Globale%20TimeLine.html", "Chronologie", "02 - TimeLine"),
             ("map/", "Carte du monde", "__map__")]
    out = []
    for href, label, sec in links:
        cur = ' aria-current="page"' if current == sec else ''
        strong = f"<strong>{label}</strong>" if sec == "__map__" else label
        out.append(f'<a href="{p}{href}"{cur}>{strong}</a>')
    return f"""<header class="site"><a class="brand" href="{p}"><img src="{p}assets/logo-mark.png" alt="">WIZECOSM</a><nav>{''.join(out)}</nav></header>"""

def rel_url(from_dir, target_rel):
    """Relative URL from a page directory to a site-root-relative target."""
    depth = 0 if from_dir in ("", ".") else len([x for x in from_dir.split(os.sep) if x])
    return ("../" * depth if depth else "./") + urllib.parse.quote(target_rel.replace(os.sep, "/"))

def all_vault_files():
    idx = {}
    for dp, dn, fn in os.walk(ROOT):
        rel = os.path.relpath(dp, ROOT)
        if rel.split(os.sep)[0] in (".git", ".obsidian", "site", "_migration-audit", "_archive", "scripts", "map-data"):
            dn[:] = []
            continue
        dn[:] = [d for d in dn if d not in (".git", ".obsidian", "_archive", "map-data")]
        for f in fn:
            idx.setdefault(f.lower(), []).append(os.path.join(dp, f))
    return idx

FILEIDX = all_vault_files()

def collect():
    pages = []
    for root in INCLUDE_ROOTS:
        base = os.path.join(ROOT, root)
        for dp, dn, fn in os.walk(base):
            for f in fn:
                if f.endswith(".md") and f not in EXCLUDE_NAMES:
                    pages.append(os.path.join(dp, f))
    for rel in INCLUDE_FILES:
        p = os.path.join(ROOT, rel)
        if os.path.exists(p): pages.append(p)
        else: print("MISSING include:", rel, file=sys.stderr)
    return sorted(set(pages))

def strip_frontmatter(t):
    if t.startswith("---"):
        end = t.find("\n---", 3)
        if end != -1: return t[end+4:].lstrip("\n"), t[3:end]
    return t, ""

def html_rel(md_path):
    return os.path.relpath(md_path, ROOT)[:-3] + ".html"

def build_map_into_site():
    raw = os.path.join(ROOT, "map-data", "raw")
    if not os.path.isdir(raw): return False
    r = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "build_map_data.py")],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print("map build failed:\n", r.stdout[-800:], r.stderr[-800:], file=sys.stderr); return False
    build = os.path.join(ROOT, "map-data", "build")
    dest = os.path.join(OUT, "map"); os.makedirs(os.path.join(dest, "data"), exist_ok=True)
    for f in os.listdir(build):
        if f.endswith(".geojson"):
            shutil.copy2(os.path.join(build, f), os.path.join(dest, "data", f))
    for f in ("texture.jpg", "favicon.png"):
        src = os.path.join(build, f)
        if os.path.exists(src): shutil.copy2(src, os.path.join(dest, f))
    tpl = open(os.path.join(ROOT, "scripts", "map_template.html"), encoding="utf-8").read()
    open(os.path.join(dest, "index.html"), "w", encoding="utf-8").write(tpl)
    return True

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    assets_dir = os.path.join(OUT, "assets"); os.makedirs(assets_dir)
    # brand assets (logo generated from the map texture, committed in vault)
    for srcname, dstname in [("WizeCosm-mark.png", "logo-mark.png"), ("WizeCosm-logo.png", "logo.png")]:
        src = os.path.join(ROOT, "05 - Assets/Logo", srcname)
        if os.path.exists(src):
            dst = os.path.join(assets_dir, dstname)
            if dstname == "logo-mark.png":
                try:
                    from PIL import Image as _Im
                    _im = _Im.open(src); _im.thumbnail((256, 256)); _im.save(dst)
                except Exception:
                    shutil.copy2(src, dst)
            else:
                shutil.copy2(src, dst)
    pages = collect()
    by_base = {}
    for p in pages:
        by_base[os.path.basename(p)[:-3].lower()] = html_rel(p)
    copied_assets = {}  # basename-lower -> dest basename
    def asset_dest(name):
        base = os.path.basename(name)
        if base.lower() in copied_assets: return copied_assets[base.lower()]
        cands = FILEIDX.get(base.lower(), [])
        if not cands: return None
        src = cands[0]
        ext = os.path.splitext(src)[1].lower()
        if ext in (".heic", ".pdf", ".drawio"): return None
        dest_name = base; dest = os.path.join(assets_dir, dest_name)
        if os.path.exists(dest) and hashlib.md5(open(dest,'rb').read()).hexdigest() != hashlib.md5(open(src,'rb').read()).hexdigest():
            dest_name = hashlib.md5(open(src,'rb').read()).hexdigest()[:6] + "-" + base
            dest = os.path.join(assets_dir, dest_name)
        if ext in (".png", ".jpg", ".jpeg") and os.path.getsize(src) > 3_000_000 and shutil.which("sips"):
            tmp = dest + ".tmp.jpg"
            subprocess.run(["sips","-Z","1600","-s","format","jpeg","-s","formatOptions","80",src,"--out",tmp], capture_output=True)
            if os.path.exists(tmp):
                dest_name = os.path.splitext(base)[0] + ".jpg"; dest = os.path.join(assets_dir, dest_name)
                shutil.move(tmp, dest)
            else: shutil.copy2(src, dest)
        else:
            shutil.copy2(src, dest)
        copied_assets[base.lower()] = dest_name
        return dest_name
    def asset_url(name, page_dir):
        dn = asset_dest(name)
        return (rel_url(page_dir, os.path.join("assets", dn)) if dn else None)

    count = 0
    nav_by_section = {}
    # prev/next within each section (encyclopedia navigation)
    sec_sorted = {}
    for _p in pages:
        _rel = os.path.relpath(_p, ROOT)
        sec_sorted.setdefault(_rel.split(os.sep)[0], []).append(_p)
    for _sec in sec_sorted:
        sec_sorted[_sec].sort(key=lambda x: os.path.basename(x).lower())
    def prev_next(p, from_dir):
        _rel = os.path.relpath(p, ROOT)
        lst = sec_sorted.get(_rel.split(os.sep)[0], [])
        try: i = lst.index(p)
        except ValueError: return "", ""
        def lab(x):
            return (os.path.basename(x)[:-3], rel_url(from_dir, html_rel(x)))
        prv = lab(lst[i-1]) if i > 0 else None
        nxt = lab(lst[i+1]) if i + 1 < len(lst) else None
        h_prev = f'<a href="{prv[1]}"><span class="pn-lab">← Page précédente</span>{prv[0]}</a>' if prv else '<span></span>'
        h_next = f'<a href="{nxt[1]}" style="text-align:right"><span class="pn-lab">Page suivante →</span>{nxt[0]}</a>' if nxt else '<span></span>'
        return h_prev, h_next
    for p in pages:
        rel = os.path.relpath(p, ROOT)
        page_dir = os.path.dirname(rel)
        depth = len([x for x in page_dir.split(os.sep) if x]) if page_dir else 0
        text = open(p, encoding="utf-8").read()
        body, fm = strip_frontmatter(text)
        def embed_repl(m):
            url = asset_url(m.group(1).strip(), page_dir)
            return f"![]({url})" if url else f"*(image : {os.path.basename(m.group(1).strip())})*"
        body = re.sub(r'!\[\[([^\]|]+)(?:\|[^\]]*)?\]\]', embed_repl, body)
        def wiki_repl(m):
            tgt, label = m.group(1).strip(), (m.group(2).strip() if m.group(2) else None)
            key = os.path.basename(tgt).lower()
            if key.endswith(".md"): key = key[:-3]
            label = label or tgt
            if key in by_base:
                return f"[{label}]({rel_url(page_dir, by_base[key])})"
            return label
        body = re.sub(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]', wiki_repl, body)
        def mdimg_repl(m):
            url = asset_url(m.group(2), page_dir)
            return f"![{m.group(1)}]({url})" if url else m.group(1)
        body = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', mdimg_repl, body)
        md = markdown.Markdown(extensions=["tables", "fenced_code", "sane_lists", "toc"],
                               extension_configs={"toc": {"permalink": False, "toc_depth": 3}})
        html_body = md.convert(body)
        html_body = re.sub(r'<img ', '<img loading="lazy" decoding="async" ', html_body)
        toc_html = ""
        try:
            toks = []
            def _walk_toc(items):
                for it in items:
                    if it.get("level", 2) >= 2:
                        toks.append((it["level"], it["id"], it["name"]))
                    _walk_toc(it.get("children", []))
            _walk_toc(md.toc_tokens)
            if len(toks) >= 2:
                lis = "".join(f'<li class="lvl{l}"><a href="#{i}">{n}</a></li>' for l, i, n in toks)
                toc_html = f'<details class="toc" open><summary>SOMMAIRE</summary><ul>{lis}</ul></details>'
        except Exception:
            toc_html = ""
        banner = ""
        if "brouillon-collecte-auto" in fm or "Éléments collectés depuis le vault" in text:
            banner = '<div class="prop">⚠️ Éléments collectés automatiquement depuis le vault (brouillon) — pistes de rédaction non canoniques, en cours de validation par l’auteur.</div>'
        title = os.path.basename(p)[:-3]
        section = rel.split(os.sep)[0]
        fav = rel_url(page_dir, "assets/logo-mark.png")
        og_img = "https://dr0ant.github.io/WizeCosm/assets/logo.png"
        desc = meta_desc(body) or f"{title} — encyclopédie WizeCosm."
        home_url = rel_url(page_dir, 'index.html')
        crumbs = f'<nav class="crumbs" aria-label="Fil d’Ariane"><a href="{home_url}">Accueil</a><span class="sep">›</span><span>{section}</span><span class="sep">›</span><span aria-current="page">{title}</span></nav>'
        h_prev, h_next = prev_next(p, page_dir)
        footer_nav = "".join(f'<a href="{rel_url(page_dir, u)}">{l}</a>' for u, l in [
            ("00 - Univers/00 - Univers HOME.html", "Univers"), ("01 - Géographie/01 - Géographie HOME.html", "Géographie"),
            ("03 - Personnages/03 - Personnages HOME.html", "Personnages"), ("04 - Arcs/04 - Arcs HOME.html", "Arcs"),
            ("02 - TimeLine/Globale TimeLine.html", "Chronologie"), ("map/index.html", "Carte du monde")])
        html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — WizeCosm</title>{meta_tags(title, desc, og_img)}{FONTS}<link rel="icon" href="{fav}"><style>{CSS}</style></head><body><a class="skiplink" href="#contenu">Aller au contenu</a><div id="progress" aria-hidden="true"></div>{nav_html(depth, section)}<main id="contenu"><article class="entry">{crumbs}<h1>{title}</h1>{banner}{toc_html}{html_body}<nav class="prevnext" aria-label="Navigation entre pages">{h_prev}{h_next}</nav></article></main><footer><nav>{footer_nav}</nav>WizeCosm — bible documentaire de l’univers · <a href="{home_url}">Accueil</a> · <a href="https://github.com/dr0ant/WizeCosm">GitHub</a></footer>{PAGE_SCRIPTS}</body></html>"""
        out_path = os.path.join(OUT, html_rel(p))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        open(out_path, "w", encoding="utf-8").write(html)
        count += 1
        section = rel.split(os.sep)[0]
        nav_by_section.setdefault(section, []).append((title, html_rel(p)))
    has_map = build_map_into_site()
    # --- index ---
    readme = os.path.join(ROOT, "Readme.md")
    rtext = open(readme, encoding="utf-8").read() if os.path.exists(readme) else ""
    rbody, _ = strip_frontmatter(rtext)
    rbody = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', rbody)
    def w2(m):
        tgt = m.group(1).strip(); key = os.path.basename(tgt).lower()
        if key.endswith(".md"): key = key[:-3]
        return (m.group(2) or tgt) if key not in by_base else f"[{m.group(2) or tgt}]({urllib.parse.quote(by_base[key].replace(os.sep,'/'))})"
    rbody = re.sub(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]', w2, rbody)
    def root_url(target):
        return urllib.parse.quote(target.replace(os.sep, "/"))
    def section_card(sec, items):
        home = next((u for t, u in items if "HOME" in t.upper()), items[0][1] if items else "index.html")
        icon, blurb = SECTION_INFO.get(sec, ("✦", ""))
        return (f'<a class="card" href="{root_url(home)}"><span class="icon" aria-hidden="true">{icon}</span><h3>{sec}</h3>'
                f'<p class="blurb">{blurb}</p><span class="chip">{len(items)} pages</span><span class="go">Ouvrir →</span></a>')
    cards = "".join(section_card(s, nav_by_section[s]) for s in sorted(nav_by_section))
    char_cards = ""
    for name, img in CHARACTERS:
        key = name.lower()
        if key not in by_base: continue
        url = root_url(by_base[key])
        dn = copied_assets.get(img.lower())
        im = f'<img loading="lazy" decoding="async" src="assets/{urllib.parse.quote(dn)}" alt="{name}">' if dn else ""
        char_cards += f'<a class="card" href="{url}">{im}<h3>{name}</h3><span class="go">Voir la fiche →</span></a>'
    all_items = []
    for sec in sorted(nav_by_section):
        for t, u in sorted(nav_by_section[sec]):
            all_items.append(f'<li data-title="{esc_attr(t.lower())} {esc_attr(sec.lower())}" data-sec="{esc_attr(sec)}"><a href="{root_url(u)}">{t}</a><span class="sec">{sec}</span></li>')
    total_pages = sum(len(v) for v in nav_by_section.values())
    def link_by_base(key, label):
        u = by_base.get(key.lower())
        return root_url(u) if u else "#"
    preface_url = link_by_base("Préface - Souvenirs d’un dieu bâtisseur", "Préface")
    pillars = f"""
<div class="pillars">
 <article class="pillar"><p class="eyebrow">La force</p><h3>Le Cosm</h3><p>Énergie primordiale : synthétisée par le corps des <strong>Yamés</strong>, manipulée par la magie des <strong>Gamés</strong>. Source de vie et de pouvoir — et de mutations.</p><a class="btn ghost" href="{link_by_base('Le Cosm','Le Cosm')}">Découvrir le Cosm</a></article>
 <article class="pillar"><p class="eyebrow">Le conflit</p><h3>Yamés &amp; Gamés</h3><p>Deux peuples, deux rapports au Cosm, une Grande Guerre des Cosmers. L’équilibre du monde tient à cette fracture.</p><a class="btn ghost" href="{link_by_base('Conflit Yamé-Gamé','Conflit')}">Le conflit Yamé-Gamé</a></article>
 <article class="pillar"><p class="eyebrow">Le danger</p><h3>Zones de front</h3><p>Glaciers irradiés, marécages lumineux, ruines antiques : là où le Cosm déforme les créatures, les <strong>Cosmers</strong> sont envoyés contenir la menace. Derrière eux, <strong>Plénitude</strong>.</p><a class="btn ghost" href="{link_by_base('Les Zones de front','Zones')}">Les zones de front</a></article>
</div>"""
    story_defs = [("Préface", "Préface - Souvenirs d’un dieu bâtisseur"), ("Phase 1", "Phase 1 - les Séquelles de la guerre"),
                  ("Phase 2", "Phase 2 - Mia"), ("Phase 3", "Phase 3 - La pluie d'étoiles"), ("Phase 4", "Phase 4 - L'équipage"),
                  ("Arc 1 · 1", "Partie 1 - La traversée"), ("Arc 1 · 2", "Partie 2 - la découverte des îles"),
                  ("Arc 1 · 3", "Partie 3 - Rencontre équipages Yamés ¦ Gamé"), ("Arc 1 · 4", "Partie 4 - Entrée en scène de Plénitude"),
                  ("Arc 1 · 5", "Partie 5 - Combat au sommet")]
    story_cards = ""
    for phase, key in story_defs:
        u = by_base.get(key.lower())
        if not u: continue
        story_cards += f'<a class="card" href="{root_url(u)}"><span class="phase">{phase}</span><h3>{key}</h3><span class="go">Lire →</span></a>'
    story_html = f'<div class="storystrip">{story_cards}</div>' if story_cards else ""
    rbody = re.sub(r'^#\s+Univers WizeCosm\s*\n', '', rbody, count=1, flags=re.M)
    rbody = re.sub(r'\[(web|_\d+)[^\]]*\]', '', rbody)
    tech_html = markdown.markdown(rbody, extensions=['tables', 'fenced_code', 'sane_lists'])
    tech_html = re.sub(r'<img ', '<img loading="lazy" decoding="async" ', tech_html)
    tech_html = re.sub(r'</?h1(\s[^>]*)?>', lambda m: m.group(0).replace('h1', 'h2'), tech_html)
    chips_html = '<button type="button" class="active" data-filter="">Tout</button>' + "".join(
        f'<button type="button" data-filter="{esc_attr(s)}">{s}</button>' for s in sorted(nav_by_section))
    hero = ""
    if has_map:
        hero = f"""<section class="hero"><img src="map/texture.jpg" alt="Carte du monde de WizeCosm" fetchpriority="high"><canvas id="embers" aria-hidden="true"></canvas>
        <div class="cap"><p class="kicker">Bible documentaire · Univers fictionnel</p><div class="caprow"><img class="mark" src="assets/logo-mark.png" alt="Emblème WizeCosm"><div><h1>WizeCosm</h1><p>Un monde façonné par l’énergie Cosm — Yamés et Gamés, Cosmers face aux créatures altérées, et la menace de Plénitude.</p>
        <div class="btnrow"><a class="btn" href="map/">Explorer la carte du monde</a><a class="btn ghost" href="{preface_url}">Commencer par la Préface</a></div></div></div></div></section>
<div class="statstrip" aria-label="Le monde en chiffres"><div><span class="n">{total_pages}</span><span class="l">pages d’encyclopédie</span></div><div><span class="n">5</span><span class="l">continents</span></div><div><span class="n">4</span><span class="l">abysses</span></div><div><span class="n">{len([c for c in CHARACTERS if c[0].lower() in by_base])}</span><span class="l">héros en vedette</span></div></div>"""
    EMBER_JS = """
<script>
(function(){var c=document.getElementById('embers');if(!c||matchMedia('(prefers-reduced-motion: reduce)').matches)return;var x=c.getContext('2d'),W,H,ps=[];
function size(){W=c.width=c.offsetWidth;H=c.height=c.offsetHeight}size();addEventListener('resize',size);
for(var i=0;i<70;i++)ps.push({x:Math.random()*2000,y:Math.random()*2000,r:.6+Math.random()*1.8,s:.15+Math.random()*.5,hue:Math.random()<.78?'232,200,122':'127,212,255',a:.15+Math.random()*.5});
(function tick(){x.clearRect(0,0,W,H);ps.forEach(function(p){p.y-=p.s;p.x+=Math.sin(p.y*.01)*.2;if(p.y<-4){p.y=H+4;p.x=Math.random()*W}
x.beginPath();x.arc(p.x%Math.max(W,1),p.y,p.r,0,7);x.fillStyle='rgba('+p.hue+','+(p.a*(.6+.4*Math.sin(p.y*.03)))+')';x.fill()});requestAnimationFrame(tick)})();})();
</script>"""
    SEARCH_JS = """
<script>
(function(){var q=document.getElementById('q'),meta=document.getElementById('search-meta'),lis=[].slice.call(document.querySelectorAll('#page-index li')),sec='';
function apply(){var v=q.value.toLowerCase().trim(),n=0;lis.forEach(function(li){var ok=(!v||li.dataset.title.includes(v))&&(!sec||li.dataset.sec===sec);li.style.display=ok?'':'none';if(ok)n++});
meta.innerHTML=n+' résultat'+(n>1?'s':'')+(sec?' dans '+sec:'')+' · appuyez sur <kbd>/</kbd> pour rechercher, <kbd>Échap</kbd> pour effacer.'}
q.addEventListener('input',apply);
document.querySelectorAll('.sectchips button').forEach(function(b){b.addEventListener('click',function(){document.querySelectorAll('.sectchips button').forEach(function(x){x.classList.remove('active')});b.classList.add('active');sec=b.dataset.filter;apply()})});
addEventListener('keydown',function(e){if(e.key==='/'&&document.activeElement!==q){e.preventDefault();q.focus()}if(e.key==='Escape'&&document.activeElement===q){q.value='';apply()}});
apply();})();
</script>"""
    index_html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>WizeCosm — univers fictionnel</title>{meta_tags("WizeCosm — univers fictionnel", "Un monde façonné par l’énergie Cosm : Yamés et Gamés, Cosmers face aux créatures altérées et à la menace de Plénitude. Carte interactive, encyclopédie et récit.", "https://dr0ant.github.io/WizeCosm/assets/logo.png")}{FONTS}<link rel="icon" href="assets/logo-mark.png"><style>{CSS}</style></head><body><a class="skiplink" href="#contenu">Aller au contenu</a><div id="progress" aria-hidden="true"></div>{nav_html(0)}<main id="contenu">
{hero}
<p class="eyebrow">Comprendre le monde</p>
<h2 style="margin-top:.2em">En trois piliers</h2>
{pillars}
<p class="eyebrow">Le récit</p>
<h2 style="margin-top:.2em">L’histoire, de la Préface au Combat au sommet</h2>
{story_html}
<p class="eyebrow">L’encyclopédie</p>
<h2 style="margin-top:.2em">Explorer par domaine</h2><div class="cards">{cards}</div>
<p class="eyebrow">Les visages du monde</p>
<h2 style="margin-top:.2em">Personnages principaux</h2><div class="cards">{char_cards}</div>
<h2>Rechercher dans l’encyclopédie</h2>
<div class="searchbar"><label class="eyebrow" for="q" style="display:block">Codex — lieux, personnages, concepts</label><input id="q" type="search" autocomplete="off" placeholder="Un lieu, un personnage, un concept… (ex. Glothäm, Tella, Plénitude)"><div class="sectchips" role="group" aria-label="Filtrer par domaine">{chips_html}</div><p id="search-meta" aria-live="polite"></p></div>
<ul id="page-index">{''.join(all_items)}</ul>
<details class="tech"><summary>PRÉSENTATION COMPLÈTE &amp; COULISSES TECHNIQUES</summary>
{tech_html}</details>
</main><footer><nav><a href="00%20-%20Univers/00%20-%20Univers%20HOME.html">Univers</a><a href="01%20-%20G%C3%A9ographie/01%20-%20G%C3%A9ographie%20HOME.html">Géographie</a><a href="03%20-%20Personnages/03%20-%20Personnages%20HOME.html">Personnages</a><a href="04%20-%20Arcs/04%20-%20Arcs%20HOME.html">Arcs</a><a href="02%20-%20TimeLine/Globale%20TimeLine.html">Chronologie</a><a href="map/">Carte du monde</a></nav>WizeCosm — bible documentaire de l’univers · <a href="https://github.com/dr0ant/WizeCosm">Code source sur GitHub</a></footer>{PAGE_SCRIPTS}{EMBER_JS}{SEARCH_JS}</body></html>"""
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(index_html)
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    total = sum(os.path.getsize(os.path.join(dp,f)) for dp,dn,fn in os.walk(OUT) for f in fn)
    print(f"pages={count} assets={len(copied_assets)} map={has_map} site_size={total/1e6:.1f}MB out={OUT}")

if __name__ == "__main__":
    main()
