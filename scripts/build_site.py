#!/usr/bin/env python3
"""Build the curated public WizeCosm site (GitHub Pages) from this vault.

Usage:  pip install markdown pillow shapely && python3 scripts/build_site.py
Output: site/  (published by .github/workflows/pages.yml)

Curated subset only: Univers, Géographie, TimeLine (synthesis), Personnages,
developed Arcs versions, Novels + interactive map (map-data/raw -> site/map/).
Raw Evernote archive, assets dumps, outlines and migration journals stay out.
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
CHARACTERS = [("Hank", "IMG_0089.png"), ("Bhaus", "IMG_0296.png"), ("Paléisto", "IMG_8425.jpg"),
              ("Öko", "IMG_3028.png"), ("Pietro", "IMG_3418.png"), ("Toël", "IMG_0137.png"),
              ("Atriak", "2021-02-02 21.41.22.png")]

CSS = """
:root{--ink:#16283f;--sea:#14507a;--gold:#b5893c;--gold2:#e8c87a;--paper:#f7f3ea;--dark:#0d1526;--mut:#6b5f45}
*{box-sizing:border-box}
body{margin:0;font-family:Georgia,'Iowan Old Style',Palatino,serif;background:var(--paper);color:#1c2733;line-height:1.65}
header.site{background:var(--dark);color:#f3ead8;padding:.7em 1.2em;display:flex;flex-wrap:wrap;gap:1em;align-items:center;position:sticky;top:0;z-index:50}
header.site a{color:#f3ead8;text-decoration:none;font-family:system-ui,sans-serif;font-size:.92em}
header.site .brand{font-family:Georgia,serif;font-size:1.3em;color:var(--gold2);letter-spacing:.05em}
header.site nav{display:flex;gap:1em;flex-wrap:wrap;margin-left:auto}
header.site a:hover{color:var(--gold2)}
main{max-width:980px;margin:0 auto;padding:1.2em 1.2em 3em}
h1{font-size:2em;color:var(--ink);border-bottom:2px solid var(--gold);padding-bottom:.25em}
h2{color:var(--ink);margin-top:1.6em} h3{color:#33506e}
a{color:var(--sea)} a:hover{color:var(--gold)}
table{border-collapse:collapse;background:#fffdf6} td,th{border:1px solid #d8cdb2;padding:.4em .7em}
pre{background:#fffdf6;border:1px solid #e3d9c3;padding:1em;overflow:auto}
img{max-width:100%}
.prop{background:#fff3cd;border:1px solid #e6c200;padding:.7em 1em;border-radius:8px;font-size:.94em;font-family:system-ui,sans-serif}
.hero{position:relative;border-radius:14px;overflow:hidden;margin:-.4em 0 1.4em;box-shadow:0 8px 30px rgba(13,21,38,.25)}
.hero img{width:100%;height:340px;object-fit:cover;display:block}
.hero .cap{position:absolute;left:0;right:0;bottom:0;background:linear-gradient(transparent,rgba(10,18,32,.88));color:#f7efdc;padding:2.2em 1.4em 1em}
.hero .cap h1{color:#f7efdc;border:none;margin:0;font-size:2.4em;letter-spacing:.03em}
.hero .cap p{margin:.3em 0 .8em;max-width:640px}
.btn{display:inline-block;background:var(--gold);color:#14100a!important;padding:.5em 1.1em;border-radius:24px;text-decoration:none;font-family:system-ui,sans-serif;font-weight:600}
.btn:hover{background:var(--gold2)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:1em;margin:1em 0}
.card{background:#fffdf6;border:1px solid #e3d9c3;border-radius:12px;padding:1em;text-decoration:none;color:inherit;display:block}
.card:hover{box-shadow:0 4px 16px rgba(22,40,63,.15)}
.card h3{margin:.2em 0 .3em;color:var(--ink)}
.card .count{font-family:system-ui,sans-serif;font-size:.8em;color:var(--mut)}
.card img{width:100%;height:150px;object-fit:cover;border-radius:8px;background:#e8e2d2}
.searchbar{position:sticky;top:54px;background:var(--paper);padding:.6em 0;z-index:40}
.searchbar input{width:100%;font-size:1.05em;padding:.55em .9em;border:1.5px solid var(--gold);border-radius:24px;background:#fffdf6;font-family:inherit}
#page-index{list-style:none;padding:0}
#page-index li{padding:.28em 0;border-bottom:1px dotted #d8cdb2}
#page-index .sec{font-family:system-ui,sans-serif;font-size:.75em;color:var(--mut);text-transform:uppercase;letter-spacing:.06em;margin-left:.6em}
footer{border-top:1px solid #e3d9c3;padding:1.2em;font-family:system-ui,sans-serif;font-size:.85em;color:var(--mut);text-align:center;background:#fffdf6}
blockquote{border-left:4px solid var(--gold);margin-left:0;padding-left:1em;color:#4a4234}
"""

NAV = """<header class="site"><a class="brand" href="/">WizeCosm</a><nav>
<a href="/00%20-%20Univers/00%20-%20Univers%20HOME.html">Univers</a>
<a href="/01%20-%20G%C3%A9ographie/01%20-%20G%C3%A9ographie%20HOME.html">Géographie</a>
<a href="/03%20-%20Personnages/03%20-%20Personnages%20HOME.html">Personnages</a>
<a href="/04%20-%20Arcs/04%20-%20Arcs%20HOME.html">Arcs</a>
<a href="/02%20-%20TimeLine/Globale%20TimeLine.html">Chronologie</a>
<a href="/map/"><strong>Carte du monde</strong></a></nav></header>"""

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
    pages = collect()
    by_base = {}
    for p in pages:
        by_base[os.path.basename(p)[:-3].lower()] = html_rel(p)
    copied_assets = {}
    def asset_url(name):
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
        copied_assets[base.lower()] = "/assets/" + urllib.parse.quote(dest_name)
        return copied_assets[base.lower()]

    favicon = '<link rel="icon" href="/map/favicon.png">' if os.path.exists(os.path.join(ROOT, "map-data", "build", "favicon.png")) else ""
    count = 0
    nav_by_section = {}
    for p in pages:
        rel = os.path.relpath(p, ROOT)
        text = open(p, encoding="utf-8").read()
        body, fm = strip_frontmatter(text)
        def embed_repl(m):
            url = asset_url(m.group(1).strip())
            return f"![]({url})" if url else f"*(image : {os.path.basename(m.group(1).strip())})*"
        body = re.sub(r'!\[\[([^\]|]+)(?:\|[^\]]*)?\]\]', embed_repl, body)
        def wiki_repl(m):
            tgt, label = m.group(1).strip(), (m.group(2).strip() if m.group(2) else None)
            key = os.path.basename(tgt).lower()
            if key.endswith(".md"): key = key[:-3]
            label = label or tgt
            if key in by_base:
                return f"[{label}](/{urllib.parse.quote(by_base[key].replace(os.sep, '/'))})"
            return label
        body = re.sub(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]', wiki_repl, body)
        def mdimg_repl(m):
            url = asset_url(m.group(2))
            return f"![{m.group(1)}]({url})" if url else m.group(1)
        body = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', mdimg_repl, body)
        html_body = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists"])
        banner = ""
        if "brouillon-collecte-auto" in fm or "Éléments collectés depuis le vault" in text:
            banner = '<div class="prop">⚠️ Éléments collectés automatiquement depuis le vault (brouillon) — pistes de rédaction non canoniques, en cours de validation par l’auteur.</div>'
        title = os.path.basename(p)[:-3]
        html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — WizeCosm</title>{favicon}<style>{CSS}</style></head><body>{NAV}<main><h1>{title}</h1>{banner}{html_body}</main><footer>WizeCosm — bible documentaire de l’univers · <a href="/">Accueil</a> · <a href="https://github.com/dr0ant/WizeCosm">GitHub</a></footer></body></html>"""
        out_path = os.path.join(OUT, html_rel(p))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        open(out_path, "w", encoding="utf-8").write(html)
        count += 1
        section = rel.split(os.sep)[0]
        nav_by_section.setdefault(section, []).append((title, "/" + urllib.parse.quote(html_rel(p).replace(os.sep, "/"))))
    has_map = build_map_into_site()
    # --- index ---
    readme = os.path.join(ROOT, "Readme.md")
    rtext = open(readme, encoding="utf-8").read() if os.path.exists(readme) else ""
    rbody, _ = strip_frontmatter(rtext)
    rbody = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', rbody)
    def w2(m):
        tgt = m.group(1).strip(); key = os.path.basename(tgt).lower()
        if key.endswith(".md"): key = key[:-3]
        return (m.group(2) or tgt) if key not in by_base else f"[{m.group(2) or tgt}](/{urllib.parse.quote(by_base[key].replace(os.sep,'/'))})"
    rbody = re.sub(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]', w2, rbody)
    def section_card(sec, items):
        home = next((u for t, u in items if "HOME" in t.upper()), items[0][1] if items else "/")
        return (f'<a class="card" href="{home}"><h3>{sec}</h3>'
                f'<div class="count">{len(items)} pages</div></a>')
    cards = "".join(section_card(s, nav_by_section[s]) for s in sorted(nav_by_section))
    char_cards = ""
    for name, img in CHARACTERS:
        key = name.lower()
        if key not in by_base: continue
        url = "/" + urllib.parse.quote(by_base[key].replace(os.sep, "/"))
        au = copied_assets.get(img.lower())
        im = f'<img src="{au}" alt="{name}">' if au else ""
        char_cards += f'<a class="card" href="{url}">{im}<h3>{name}</h3></a>'
    all_items = []
    for sec in sorted(nav_by_section):
        for t, u in sorted(nav_by_section[sec]):
            all_items.append(f'<li data-title="{t.lower()} {sec.lower()}"><a href="{u}">{t}</a><span class="sec">{sec}</span></li>')
    hero = ""
    if has_map:
        hero = """<section class="hero"><img src="map/texture.jpg" alt="Carte du monde de WizeCosm">
        <div class="cap"><h1>WizeCosm</h1><p>Un monde façonné par l’énergie Cosm — Yamés et Gamés, Cosmers face aux créatures altérées, et la menace de Plénitude.</p>
        <a class="btn" href="map/">🌍 Explorer la carte du monde</a></div></section>"""
    index_html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>WizeCosm — univers fictionnel</title>{favicon}<style>{CSS}</style></head><body>{NAV}<main>
{hero}
<h2 style="margin-top:.4em">Présentation</h2>
{markdown.markdown(rbody, extensions=['tables','fenced_code'])}
<h2>Explorer par domaine</h2><div class="cards">{cards}</div>
<h2>Personnages principaux</h2><div class="cards">{char_cards}</div>
<h2>Rechercher dans l’encyclopédie</h2>
<div class="searchbar"><input id="q" type="search" placeholder="Un lieu, un personnage, un concept… (ex. Glothäm, Tella, Plénitude)"></div>
<ul id="page-index">{''.join(all_items)}</ul>
<script>document.getElementById('q').addEventListener('input',v=>{{const q=v.target.value.toLowerCase();document.querySelectorAll('#page-index li').forEach(li=>li.style.display=li.dataset.title.includes(q)?'':'none');}});</script>
</main><footer>WizeCosm — bible documentaire de l’univers · <a href="https://github.com/dr0ant/WizeCosm">Code source sur GitHub</a></footer></body></html>"""
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(index_html)
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    total = sum(os.path.getsize(os.path.join(dp,f)) for dp,dn,fn in os.walk(OUT) for f in fn)
    print(f"pages={count} assets={len(copied_assets)} map={has_map} site_size={total/1e6:.1f}MB out={OUT}")

if __name__ == "__main__":
    main()
