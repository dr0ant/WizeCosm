#!/usr/bin/env python3
"""Reconcile PostGIS `wizemap` exports (map-data/raw/*.geojson) into Obsidian.

Append-only, sourced sections ("Toponymes cartographiques (PostGIS wizemap,
export 2026-12-15)") to continent notes, create stub sheets for map-only
places, fill zones-de-front list. Idempotent: sections are only appended
when the marker is absent. No existing canon text is modified.
"""
import json, os, sys
from shapely.geometry import shape, Point
from shapely.ops import unary_union

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "map-data", "raw")
MARK = "Toponymes cartographiques (PostGIS wizemap"

def load(name):
    return json.load(open(os.path.join(RAW, name + ".geojson")))

def feats(name): return load(name)["features"]

continents_raw = feats("continents")
# merge wrap-split continents
MERGE = {"Aldisil - Ouest": "Aldisil", "Aldisil - EST": "Aldisil",
         "Kritia - NORD": "Kritia", "Kritia SUD": "Kritia"}
by_cont = {}
for f in continents_raw:
    nm = MERGE.get(f["properties"]["name"], f["properties"]["name"])
    by_cont.setdefault(nm, []).append(shape(f["geometry"]))
cont_shapes = {k: unary_union(v) for k, v in by_cont.items()}
pays_raw = feats("pays")
pays_shapes = {f["properties"]["name"]: shape(f["geometry"]) for f in pays_raw}

# pays -> continent : DB continent_id where known, else textual DB (wiz_geographie)
CONT_ID = {1: "Aldisil", 2: "Aldisil", 3: "Kramargue", 4: "Amarthie", 5: "Kritia", 6: "Kritia", 7: "Archipel Emergé"}
PARENT = {
 "Arieth":"Kritia","Atrieth":"Kritia","Daratieth":"Kritia","Kamieth":"Kritia","Tahteh":"Kritia",
 "Asiar":"Abysses de Ktana","Posemagne":"Abysses de N'yla",
 "Azizia":"Aldisil","Helron":"Aldisil","Kraine":"Aldisil",
 "Cité Etat de Glothäm":"Amarthie","Cloudia":"Amarthie","Contria":"Amarthie","Sterdia":"Amarthie",
 "Cristal":"Kramargue","Rariss":"Kramargue","Îles émergées":"Archipel Emergé",
 "Archipel des Glaciers":"Aldisil","Archipel Touchant":"Aldisil","archipel Alkir":"Aldisil",
}
CAP2PAYS = {
 "Ahometh":"Daratieth","Akoray":"Kraine","Akÿl":"Sterdia","Crork":"Cristal","Franball":"Azizia",
 "Fray":"Contria","Frillion":"Posemagne","Frittion":"Asiar","Garok":"Rariss","Glothäm":"Cité Etat de Glothäm",
 "Helboug":"Helron","Aki":"Îles émergées","Daki":"Îles émergées","Raki":"Îles émergées",
 "Irameth":"Arieth","Koma":"Cloudia","Merketh":"Atrieth","Naketh":"Kamieth","Sekmeth":"Tahteh",
}
pays_cont = {}
for f in pays_raw:
    nm = f["properties"]["name"]
    pays_cont[nm] = CONT_ID.get(f["properties"].get("continent_id")) or PARENT.get(nm, "Inconnu")

def assign(pt):
    for nm, sh in pays_shapes.items():
        if sh.contains(pt): return pays_cont.get(nm, "Inconnu"), nm
    for nm, sh in cont_shapes.items():
        if sh.contains(pt): return nm, ""
    for f in feats("abysses"):
        if shape(f["geometry"]).contains(pt): return f["properties"]["name"], ""
    # nearest continent centroid fallback
    best = min(cont_shapes.items(), key=lambda kv: kv[1].centroid.distance(pt))
    return best[0], ""

def collect(layer, name_key="name"):
    out = {}
    for f in feats(layer):
        g = shape(f["geometry"])
        pt = g.centroid if not g.geom_type.startswith("Point") else g
        cont, pays = assign(pt)
        label = f["properties"].get(name_key) or f["properties"].get("nom") or "?"
        out.setdefault(cont, []).append((label, f["properties"]))
    return out

cap = collect("capitales", "name")
ports = collect("ports")
lacs = collect("lacs")
rivs = collect("rivieres")
fronts = collect("front_zones")
villes = collect("villes")
vshape = collect("ville_shape")

CONT_FILES = {
 "Amarthie": "01 - Géographie/Continents/L'Amarthie.md",
 "Aldisil": "01 - Géographie/Continents/L'Aldisil.md",
 "Kramargue": "01 - Géographie/Continents/La Kramargue.md",
 "Kritia": "01 - Géographie/Continents/La Kritia.md",
 "Abysses de Ktana": "01 - Géographie/Continents/Les Abysses de Ktana.md",
 "Abysses de N'yla": "01 - Géographie/Continents/Les Abysses de N'yla.md",
}
def fmt(items, extra=""):
    if not items: return "—"
    seen = []
    for label, props in items:
        s = label + ((" " + extra(props)) if extra else "")
        if s not in seen: seen.append(s)
    return "; ".join(seen)

def _type(pr): return "(" + str(pr.get("type")) + ")"
def _alter(pr): return "(alt. " + str(pr.get("alter_leve")) + ")"

for cont, rel in CONT_FILES.items():
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p): print("skip missing", rel); continue
    t = open(p, encoding="utf-8").read()
    if MARK in t: print("already reconciled", rel); continue
    sec = f"\n\n## Toponymes cartographiques (PostGIS wizemap, export 2026-12-15)\n\n"
    sec += "> Source : projet QGIS `WizeCosmMapQGIS.qgz` (2025-10-26) / PostGIS `wizecosm_NAS.wizemap` (exporté le 2026-12-15), assignation spatiale continent/pays recalculée. Noms et factions DB ≠ canon Obsidian : voir `_migration-audit/conflits-a-arbitrer.md` § Carte/PostGIS.\n\n"
    sec += f"- **Capitales** : {fmt(cap.get(cont,[]))}\n"
    sec += "- **Ports** : " + fmt(ports.get(cont, []), _type) + "\n"
    sec += f"- **Lacs** : {fmt(lacs.get(cont,[]))}\n"
    sec += "- **Rivières/fleuves** : " + fmt(rivs.get(cont, []), _type) + "\n"
    sec += "- **Zones de front** (niveau d'altération DB 1–5) : " + fmt(fronts.get(cont, []), _alter) + "\n"
    sec += f"- **Villes (points)** : {fmt(villes.get(cont,[]))}\n"
    sec += f"- **Formes urbaines cartographiées** : {fmt(vshape.get(cont,[]))}\n"
    open(p, "w", encoding="utf-8").write(t.rstrip() + sec)
    print("appended toponyms:", rel)

# --- Zones de front list into Univers note ---
zf = os.path.join(ROOT, "00 - Univers/Les Cosmers/Les Zones de front.md")
if os.path.exists(zf):
    t = open(zf, encoding="utf-8").read()
    if "Inventaire PostGIS" not in t:
        lines = ["\n\n## Inventaire PostGIS (wizemap.front_zones, export 2026-12-15)\n",
                 "31 zones cartographiées avec un niveau d'altération DB entier de 1 à 5 (échelle non documentée dans les notes — interprétation du créateur requise) :\n"]
        for f in sorted(feats("front_zones"), key=lambda x: (x["properties"].get("alter_leve") or 0, x["properties"].get("name") or "")):
            g = shape(f["geometry"]); c = g.centroid
            lines.append(f"- {f['properties'].get('name')} — altération {f['properties'].get('alter_leve')} (centroïde {c.x:.1f}, {c.y:.1f})")
        open(zf, "w", encoding="utf-8").write(t.rstrip() + "\n".join(lines) + "\n")
        print("zones de front appended")

# --- Crevasse d'Helboug (Zone_of_interest) ---
cr = os.path.join(ROOT, "Crevasse d’Helboug.md")
if os.path.exists(cr):
    t = open(cr, encoding="utf-8").read()
    if "Zone_of_interest" not in t:
        note = ("\n\n## Zone d'intérêt cartographique (PostGIS, 2026-12-15)\n\n"
                "- `wizemap.Zone_of_interest` : **Crevasse d'Helboug**, niveau 75.\n"
                "- Mentionnée dans [[L'Aldisil]] comme ancien champ de bataille aux abords d'Helboug, à créatures Fustilisiennes altérées.\n")
        open(cr, "w", encoding="utf-8").write(t.rstrip() + note); print("crevasse updated")

# --- stub sheets for map-only places ---
def stub(rel, title, body):
    p = os.path.join(ROOT, rel)
    if os.path.exists(p): return
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(
        f"---\ntype: lieu\nstatut: fiche créée 2026-12-15 depuis PostGIS wizemap (à compléter)\n---\n# {title}\n\n{body}\n")
    print("stub created:", rel)

capinfo = {}
for f in feats("capitales"):
    pr = f["properties"]; c = shape(f["geometry"]).centroid
    capinfo[pr["name"]] = (pr.get("faction"), CAP2PAYS.get(pr["name"], ""), c.x, c.y)
for nm, (fac, pays, x, y) in sorted(capinfo.items()):
    if nm in ("Glothäm","Helboug","Fray","Merketh","Frillion","Frittion","Garok"):
        continue  # existing sheets (Garok: existing Garock sheet covers the variant discussion)
    cont = pays_cont.get(pays, "")
    stub(f"01 - Géographie/Capitales/{nm}.md", nm,
         f"Capitale signalée en cartographie : pays **{pays}** ({cont}), faction DB **{fac}**, coordonnées PostGIS ({x:.2f}, {y:.2f}). "
         f"Parenté selon la table textuelle `wizecosm.wiz_geographie`. À compléter depuis les notes sources ; ne pas canoniser au-delà.")
for nm, parent in [("Asiar","Abysses de Ktana"),("Posemagne","Abysses de N'yla")]:
    capn = "Frittion" if nm == "Asiar" else "Frillion"
    stub(f"01 - Géographie/Pays/{nm}.md", nm,
         f"Pays abyssal de **{parent}** (table textuelle `wizecosm.wiz_geographie`, export 2026-12-15), capitale cartographiée [[{capn}]]. "
         f"Aucune fiche narrative dans le vault à ce jour : à compléter depuis les notes Phoséidiens/Ktana/N'Yla.")
print("reconcile done. pays_cont:", pays_cont)
