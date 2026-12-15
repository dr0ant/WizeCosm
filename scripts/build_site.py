#!/usr/bin/env python3
"""Build the curated public WizeCosm site (GitHub Pages) from this vault.

Usage:  pip install markdown && python3 scripts/build_site.py
Output: site/  (publish the *contents* of site/ on the gh-pages branch)

Curated subset only: Univers, Géographie, TimeLine (synthesis), Personnages,
developed Arcs versions, Novels. Raw Evernote archive, assets dumps, outlines
and migration journals stay out of the public site.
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

def all_vault_files():
    idx = {}
    for dp, dn, fn in os.walk(ROOT):
        rel = os.path.relpath(dp, ROOT)
        if rel.split(os.sep)[0] in (".git", ".obsidian", "site", "_migration-audit", "_archive", "scripts"):
            dn[:] = []
            continue
        dn[:] = [d for d in dn if d not in (".git", ".obsidian", "_archive")]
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
    rel = os.path.relpath(md_path, ROOT)[:-3] + ".html"
    return rel

def main():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(OUT)
    assets_dir = os.path.join(OUT, "assets"); os.makedirs(assets_dir)
    pages = collect()
    # basename -> html rel (for wikilinks)
    by_base = {}
    for p in pages:
        by_base[os.path.basename(p)[:-3].lower()] = html_rel(p)
    copied_assets = {}
    def asset_url(name):
        """Copy vault file `name` (basename or path) into site/assets, return URL name or None."""
        base = os.path.basename(name)
        if base.lower() in copied_assets: return copied_assets[base.lower()]
        cands = FILEIDX.get(base.lower(), [])
        if not cands: return None
        src = cands[0]
        ext = os.path.splitext(src)[1].lower()
        if ext in (".heic", ".pdf", ".drawio"):
            return None
        dest_name = base
        dest = os.path.join(assets_dir, dest_name)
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

    CSS = """body{font-family:Georgia,serif;max-width:880px;margin:2em auto;padding:0 1em;line-height:1.65;color:#1a1a1a}
    nav{font-family:sans-serif;font-size:.9em;border-bottom:1px solid #ccc;padding-bottom:.6em;margin-bottom:1.5em}
    .prop{background:#fff3cd;border:1px solid #e6c200;padding:.6em 1em;border-radius:6px;font-size:.92em}
    table{border-collapse:collapse} td,th{border:1px solid #bbb;padding:.35em .6em} pre{background:#f4f4f4;padding:1em;overflow:auto}
    img{max-width:100%} h1{font-size:1.7em} a{color:#7a3b00}"""
    count = 0
    nav_by_section = {}
    for p in pages:
        rel = os.path.relpath(p, ROOT)
        text = open(p, encoding="utf-8").read()
        body, fm = strip_frontmatter(text)
        # image embeds ![[x]] / ![[x|alias]]
        def embed_repl(m):
            url = asset_url(m.group(1).strip())
            return f"![]({url})" if url else f"*(image : {os.path.basename(m.group(1).strip())})*"
        body = re.sub(r'!\[\[([^\]|]+)(?:\|[^\]]*)?\]\]', embed_repl, body)
        # wikilinks
        def wiki_repl(m):
            tgt, label = m.group(1).strip(), (m.group(2).strip() if m.group(2) else None)
            key = os.path.basename(tgt).lower()
            if key.endswith(".md"): key = key[:-3]
            label = label or tgt
            if key in by_base:
                href = "/" + urllib.parse.quote(by_base[key].replace(os.sep, "/"))
                return f"[{label}]({href})"
            return label
        body = re.sub(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]', wiki_repl, body)
        # local markdown image links
        def mdimg_repl(m):
            url = asset_url(m.group(2))
            return f"![{m.group(1)}]({url})" if url else m.group(1)
        body = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', mdimg_repl, body)
        html_body = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists"])
        banner = ""
        if "brouillon-collecte-auto" in fm or "Éléments collectés depuis le vault" in text:
            banner = '<div class="prop">⚠️ Éléments collectés automatiquement depuis le vault (brouillon) — pistes de rédaction non canoniques, en cours de validation par l’auteur.</div>'
        title = os.path.basename(p)[:-3]
        html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} — WizeCosm</title><style>{CSS}</style></head><body><nav><a href="/">WizeCosm</a> · <a href="/00%20-%20Univers/00%20-%20Univers%20HOME.html">Univers</a> · <a href="/01%20-%20G%C3%A9ographie/01%20-%20G%C3%A9ographie%20HOME.html">Géographie</a> · <a href="/03%20-%20Personnages/03%20-%20Personnages%20HOME.html">Personnages</a> · <a href="/04%20-%20Arcs/04%20-%20Arcs%20HOME.html">Arcs</a> · <a href="/02%20-%20TimeLine/Globale%20TimeLine.html">Chronologie</a></nav><h1>{title}</h1>{banner}{html_body}</body></html>"""
        out_path = os.path.join(OUT, html_rel(p))
        os.makedirs(os.path.dirname(out_path), exist_ok=True)
        open(out_path, "w", encoding="utf-8").write(html)
        count += 1
        section = rel.split(os.sep)[0]
        nav_by_section.setdefault(section, []).append((title, "/" + urllib.parse.quote(html_rel(p).replace(os.sep, "/"))))
    # index page from Readme + section lists
    readme = os.path.join(ROOT, "Readme.md")
    rtext = open(readme, encoding="utf-8").read() if os.path.exists(readme) else ""
    rbody, _ = strip_frontmatter(rtext)
    rbody = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', rbody)
    def w2(m):
        tgt = m.group(1).strip(); key = os.path.basename(tgt).lower()
        if key.endswith(".md"): key = key[:-3]
        return (m.group(2) or tgt) if key not in by_base else f"[{m.group(2) or tgt}](/{urllib.parse.quote(by_base[key].replace(os.sep,'/'))})"
    rbody = re.sub(r'\[\[([^\]|#]+)(?:#[^\]|]*)?(?:\|([^\]]*))?\]\]', w2, rbody)
    lists = ""
    for sec in sorted(nav_by_section):
        lists += f"<h2>{sec}</h2><ul>" + "".join(
            f'<li><a href="{u}">{t}</a></li>' for t, u in sorted(nav_by_section[sec])) + "</ul>"
    index_html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>WizeCosm — univers fictionnel</title><style>{CSS}</style></head><body><h1>WizeCosm</h1>{markdown.markdown(rbody, extensions=['tables','fenced_code'])}<hr><h2>Explorer l’univers</h2>{lists}<p><em>Site public curaté du projet WizeCosm (bible documentaire Obsidian). Les notes provisoires et brouillons de travail ne sont pas publiés ici.</em></p></body></html>"""
    open(os.path.join(OUT, "index.html"), "w", encoding="utf-8").write(index_html)
    # .nojekyll so Pages serves raw html without Jekyll processing
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    total = sum(os.path.getsize(os.path.join(dp,f)) for dp,dn,fn in os.walk(OUT) for f in fn)
    print(f"pages={count} assets={len(copied_assets)} site_size={total/1e6:.1f}MB out={OUT}")

if __name__ == "__main__":
    main()
