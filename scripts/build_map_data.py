#!/usr/bin/env python3
"""Build web-map data + textures from PostGIS exports in map-data/raw/.

Outputs (map-data/build/):
  *.geojson enriched layers, texture.jpg (equirectangular 4096x2048 rendered
  from the polygons — this is also the globe texture), info.json.

Run:  pip install shapely pillow && python3 scripts/build_map_data.py
Called automatically at the end of build_site.py when raw data exists.
"""
import json, os, sys
from shapely.geometry import shape, Point, mapping
from shapely.ops import unary_union
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "map-data", "raw")
OUT = os.path.join(ROOT, "map-data", "build")

MERGE = {"Aldisil - Ouest": "Aldisil", "Aldisil - EST": "Aldisil",
         "Kritia - NORD": "Kritia", "Kritia SUD": "Kritia"}
CONT_ID = {1: "Aldisil", 2: "Aldisil", 3: "Kramargue", 4: "Amarthie", 5: "Kritia", 6: "Kritia", 7: "Archipel Emergé"}
PARENT = {
 "Arieth":"Kritia","Atrieth":"Kritia","Daratieth":"Kritia","Kamieth":"Kritia","Tahteh":"Kritia",
 "Asiar":"Abysses de Ktana","Posemagne":"Abysses de N'yla",
 "Azizia":"Aldisil","Helron":"Aldisil","Kraine":"Aldisil",
 "Cité Etat de Glothäm":"Amarthie","Cloudia":"Amarthie","Contria":"Amarthie","Sterdia":"Amarthie",
 "Cristal":"Kramargue","Rariss":"Kramargue","Archipel Îles émergées":"Archipel Emergé",
 "Archipel des Glaciers":"Aldisil","Archipel Touchant":"Aldisil","archipel Alkir":"Aldisil",
}
CAP2PAYS = {
 "Ahometh":"Daratieth","Akoray":"Kraine","Akÿl":"Sterdia","Crork":"Cristal","Franball":"Azizia",
 "Fray":"Contria","Frillion":"Posemagne","Frittion":"Asiar","Garok":"Rariss","Glothäm":"Cité Etat de Glothäm",
 "Helboug":"Helron","Aki":"Archipel Îles émergées","Daki":"Archipel Îles émergées","Raki":"Archipel Îles émergées",
 "Irameth":"Arieth","Koma":"Cloudia","Merketh":"Atrieth","Naketh":"Kamieth","Sekmeth":"Tahteh",
}
PALETTE = {
 "Aldisil": (47, 125, 79), "Amarthie": (105, 168, 107), "Kramargue": (166, 138, 75),
 "Kritia": (196, 123, 74), "Archipel Emergé": (63, 157, 176),
 "Abysses de Ktana": (35, 80, 110), "Abysses de N'yla": (35, 80, 110),
 "Abysses de Nacci": (28, 66, 94), "Abysses oubliés": (28, 66, 94),
}
CONT_INFO = {
 "Amarthie": {"faction": "Yamé (Cité-État de Glothäm neutre)", "peuple": "Hommes", "capitale": "Glothäm (cité-état centrale)", "desc": "Continent enroulé sur lui-même autour d'une mer intérieure en spirale, carrefour commercial de la faction Yamé. Quatre pays : Glothäm, Contria, Sterdia, Cloudia.", "note": "01 - Géographie/Continents/L'Amarthie.html"},
 "Aldisil": {"faction": "Gamé", "peuple": "Sar-Elfs, Elfs de l'arbre, Fustilisiens", "capitale": "Helboug (siège Gamé)", "desc": "Continent des elfes, traversé par la bordure de carte à l'est comme à l'ouest (un seul continent, Aldisil-Ouest + Aldisil-Est dans la base). Helron, Kraine et l'Azizia.", "note": "01 - Géographie/Continents/L'Aldisil.html"},
 "Kramargue": {"faction": "Yamé", "peuple": "Nains et Orcs (alliance de la Pierre et du Sang)", "capitale": "Cristal (naine, cap. cartographiée Crork) — voir conflit Garok", "desc": "Continent le plus riche en ressources minières du monde : Cristal (nains) et Rariss (orcs nomades), monnaie commune le Kyrr.", "note": "01 - Géographie/Continents/La Kramargue.html"},
 "Kritia": {"faction": "Yamé / Gamé (Y|G)", "peuple": "Hommes (société militarisée)", "capitale": "Merketh (Atrieth), unifiée par la reine Safiya", "desc": "Terres arides au sable rouge, pays d'Arieth, Atrieth, Kamieth, Tahteh et Daratieth. En deux morceaux sur la carte (Nord en haut, Sud en bas).", "note": "01 - Géographie/Continents/La Kritia.html"},
 "Archipel Emergé": {"faction": "Neutre (nouveau)", "peuple": "Expéditions Yamé et Gamé rivales", "capitale": "Campement de Raki", "desc": "Archipel d'îles récentes au large, source d'altérations de Cosm convoitée par les deux factions (Arc 1 : le voyage de Hank).", "note": "01 - Géographie/Continents/L'Archipel des îles émergées.html"},
}
PAYS_INFO = {
 "Azizia": ("Aldisil", "Franball", "Elfs de l'arbre et Fustilisiens", "Région montagneuse et glaciale, temples géants de marbre et de roche ; ses pierres sacrées servent aux fondations elfiques."),
 "Helron": ("Aldisil", "Helboug", "Sar-Elfs", "Nation tempérée sar-elfe centrée sur Helboug, cœur politique et spirituel de la faction Gamé."),
 "Kraine": ("Aldisil", "Akoray", "Elfs de l'arbre, Sar-Elfs, Fustilisiens", "Sud chaud et mixte, administré conjointement par les Elfs de l'arbre et les Fustilisiens après de longues guerres."),
 "Cristal": ("Kramargue", "Crork", "Nains", "Pays nain des montagnes, cités gouvernées par des familles régentes, métallurgie et extraction."),
 "Rariss": ("Kramargue", "Garok", "Orcs", "Tribus orcs autonomes et nomades, Conclave des Tribus ; villes cartographiées : Aradull, Draskara, Emarion, Jifu, Karmazon…"),
 "Arieth": ("Kritia", "Irameth", "Hommes", "Nord de Kritia, montagnes fraîches : meilleures conditions de vie, élevage possible, agriculture limitée par l'eau."),
 "Atrieth": ("Kritia", "Merketh", "Hommes", "Plus vaste pays de Kritia, unifié par la force ; Merketh au centre grâce au fleuve le Jonchais."),
 "Kamieth": ("Kritia", "Naketh", "Hommes", "Plus défavorisé et moins peuplé, quasi désertique, vestiges d'anciennes civilisations."),
 "Tahteh": ("Kritia", "Sekmeth", "Hommes", "Très côtier : pêche et piraterie, en conflit avec Daratieth."),
 "Daratieth": ("Kritia", "Ahometh", "Hommes", "Riche par sa proximité avec l'Amarthie et Contria : hub commercial, ports sécurisés anti-pirates."),
 "Cloudia": ("Amarthie", "Koma", "Hommes", "Sud vaste et marécageux, le plus étendu d'Amarthie : agriculture, élevage, canaux de la mer intérieure spirale."),
 "Contria": ("Amarthie", "Fray", "Hommes", "Boisée et montagneuse, artisans : meilleure manufacture d'Amarthie. Fray y est la ville de la forge de Hank."),
 "Sterdia": ("Amarthie", "Akÿl", "Hommes", "Petit pays côtier : pêche et plus grand hub d'import/export d'Amarthie, presque un gigantesque port."),
 "Cité Etat de Glothäm": ("Amarthie", "Glothäm", "Divers (ville libre)", "Cité-état centrale au cœur de la spirale d'Amarthie : politique, finance, zone libre et quartier général Yamé selon les notes (statut à arbitrer)."),
 "Asiar": ("Abysses de Ktana", "Frittion", "Phoséidiens (Gamé)", "Pays abyssal du nord (fiche créée depuis PostGIS, 2026-12)."),
 "Posemagne": ("Abysses de N'yla", "Frillion", "Phoséidiens (Yamé)", "Pays abyssal du sud (fiche créée depuis PostGIS, 2026-12)."),
 "Archipel Îles émergées": ("Archipel Emergé", "Raki (avec Aki et Daki)", "Expéditions Yamé/Gamé", "Îles émergées de l'Arc 1 : campement de Raki, avant-poste Yamé face au camp Gamé des Îles Jumelles."),
 "Archipel des Glaciers": ("Aldisil", "—", "—", "Archipel cartographié en base (continent_id Aldisil-Ouest), non documenté dans les notes."),
 "Archipel Touchant": ("Aldisil", "—", "—", "Archipel cartographié en base (continent_id Aldisil-Ouest), non documenté dans les notes."),
 "archipel Alkir": ("Aldisil", "—", "—", "Archipel cartographié en base (continent_id Aldisil-Est), non documenté dans les notes."),
}

def load(name):
    return json.load(open(os.path.join(RAW, name + ".geojson")))["features"]

def feat(geom, props):
    return {"type": "Feature", "geometry": mapping(geom), "properties": props}

def collection(features):
    return {"type": "FeatureCollection", "features": features}

def main():
    os.makedirs(OUT, exist_ok=True)
    # --- continents merged ---
    cont_geoms = {}
    for f in load("continents"):
        nm = MERGE.get(f["properties"]["name"], f["properties"]["name"])
        cont_geoms.setdefault(nm, []).append(shape(f["geometry"]))
    cont_shapes = {k: unary_union(v) for k, v in cont_geoms.items()}
    # abysses shapes (for assignment fallback + layer)
    abyss_feats = load("abysses")
    abyss_shapes = {f["properties"]["name"]: shape(f["geometry"]) for f in abyss_feats}

    def assign(pt):
        for nm, sh in cont_shapes.items():
            if sh.contains(pt): return nm
        for nm, sh in abyss_shapes.items():
            if sh.contains(pt): return nm
        return min(cont_shapes.items(), key=lambda kv: kv[1].centroid.distance(pt))[0]

    # --- enriched layers ---
    cont_out = []
    for nm, sh in sorted(cont_shapes.items()):
        info = CONT_INFO.get(nm, {})
        cont_out.append(feat(sh, {"name": nm, "kind": "continent", **info}))
    json.dump(collection(cont_out), open(os.path.join(OUT, "continents.geojson"), "w"), ensure_ascii=False)

    pays_out = []
    for f in load("pays"):
        pr = f["properties"]; nm = pr["name"]
        cont = CONT_ID.get(pr.get("continent_id")) or PARENT.get(nm) or assign(shape(f["geometry"]).centroid)
        d = PAYS_INFO.get(nm, (cont, "—", "—", ""))
        pays_out.append(feat(shape(f["geometry"]), {
            "name": nm, "kind": "pays", "continent": cont, "capitale": d[1],
            "peuple": d[2], "desc": d[3],
            "note": f"01 - Géographie/Pays/{nm}.html"}))
    json.dump(collection(pays_out), open(os.path.join(OUT, "pays.geojson"), "w"), ensure_ascii=False)

    aby_out = []
    ABY_INFO = {
        "Abysses de Ktana": ("Gamé", "Frittion", "Phoséidiens du nord, symbiose magique, capitale Frittion."),
        "Abysses de N'yla": ("Yamé", "Frillion", "Phoséidiens du sud, ingénierie sous-marine, capitale Frillion."),
        "Abysses de Nacci": ("— (ancien empire unifié, détruit)", "—", "Ancien empire abyssal central, détruit pendant le Chaos ; l'aquarelle le nomme « Abysses de Netré »."),
        "Abysses oubliés": ("—", "—", "Région abyssale oubliée au sud de l'Amarthie (aquarelle)."),
    }
    for f in abyss_feats:
        nm = f["properties"]["name"]; fac, cap, desc = ABY_INFO.get(nm, ("", "", ""))
        aby_out.append(feat(shape(f["geometry"]), {"name": nm, "kind": "abysses", "faction": fac, "capitale": cap, "desc": desc}))
    json.dump(collection(aby_out), open(os.path.join(OUT, "abysses.geojson"), "w"), ensure_ascii=False)

    cap_out = []
    for f in load("capitales"):
        pr = f["properties"]; nm = pr["name"]; pays = CAP2PAYS.get(nm, "")
        fac = pr.get("faction") or ""
        note = ""
        if nm == "Frittion": fac, note = "Gamé", "Faction corrigée d'après le canon Obsidian (la base disait Yamé — conflit n°40)."
        if nm == "Frillion": fac, note = "Yamé", "Faction corrigée d'après le canon Obsidian (la base disait Gamé — conflit n°40)."
        c = shape(f["geometry"]).centroid
        cap_out.append(feat(shape(f["geometry"]), {"name": nm, "kind": "capitale", "faction": fac,
            "faction_db": pr.get("faction"), "pays": pays, "continent": PARENT.get(pays, ""),
            "desc": note, "lon": round(c.x, 3), "lat": round(c.y, 3),
            "note": f"01 - Géographie/Capitales/{"Garock" if nm=="Garok" else nm}.html"}))
    json.dump(collection(cap_out), open(os.path.join(OUT, "capitales.geojson"), "w"), ensure_ascii=False)

    def simple(layer, kind, name_key="name", extra=None):
        out = []
        for f in load(layer):
            pr = f["properties"]
            g = shape(f["geometry"])
            props = {"name": pr.get(name_key) or pr.get("nom") or "?", "kind": kind, "continent": assign(g.centroid)}
            if extra: props.update({k: pr.get(k) for k in extra})
            out.append(feat(g, props))
        json.dump(collection(out), open(os.path.join(OUT, layer + ".geojson"), "w"), ensure_ascii=False)
        return out

    simple("ports", "port", extra=["type"])
    simple("lacs", "lac")
    simple("rivieres", "riviere", extra=["type"])
    fronts = simple("front_zones", "zone_front", extra=["alter_leve"])
    simple("zones_interet", "zone_remarquable", extra=["level"])
    simple("ville_shape", "ville")
    villes_out = []
    for f in load("villes"):
        pr = f["properties"]
        villes_out.append(feat(shape(f["geometry"]).centroid,
            {"name": pr.get("name") or "?", "kind": "ville", "pays": pr.get("pays") or "", "continent": assign(shape(f["geometry"]).centroid)}))
    json.dump(collection(villes_out), open(os.path.join(OUT, "villes.geojson"), "w"), ensure_ascii=False)

    # --- textures (equirectangular) ---
    W, H = 4096, 2048
    def X(lon): return (lon + 180) / 360 * W
    def Y(lat): return (90 - lat) / 180 * H
    img = Image.new("RGB", (W, H))
    top, mid = (10, 42, 72), (22, 92, 138)
    _d0 = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] + (mid[i] - top[i]) * (2 * t if t < .5 else 2 * (1 - t))) for i in range(3))
        _d0.line([(0, y), (W, y)], fill=c)
    draw = ImageDraw.Draw(img, "RGBA")
    def draw_geom(g, fill=None, outline=None, width=2, alpha=255):
        polys = []
        if g.geom_type == "Polygon": polys = [g]
        elif g.geom_type == "MultiPolygon": polys = list(g.geoms)
        lines = []
        if g.geom_type in ("LineString", "MultiLineString"):
            lines = list(g.geoms) if g.geom_type == "MultiLineString" else [g]
        for dx in (-W, 0, W):
            for p in polys:
                for ring in [p.exterior] + list(p.interiors):
                    pts = [(X(c[0]) + dx, Y(c[1])) for c in ring.coords]
                    if fill: draw.polygon(pts, fill=fill + (alpha,))
                    if outline: draw.line(pts + [pts[0]], fill=outline + (alpha,), width=width)
            for ln in lines:
                pts = [(X(c[0]) + dx, Y(c[1])) for c in ln.coords]
                draw.line(pts, fill=outline + (alpha,), width=width)
    for nm, sh in abyss_shapes.items():
        draw_geom(sh, fill=PALETTE.get(nm, (18, 47, 71)))
    for nm, sh in cont_shapes.items():
        draw_geom(sh, fill=PALETTE.get(nm, (90, 140, 90)))
    for f in pays_out:
        draw_geom(shape(f["geometry"]), outline=(255, 255, 255), width=2, alpha=200)
    for lay in ("rivieres",):
        for f in load(lay): draw_geom(shape(f["geometry"]), outline=(127, 216, 255), width=3, alpha=220)
    for f in load("lacs"):
        draw_geom(shape(f["geometry"]), fill=(77, 185, 245))
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for f in load("front_zones"):
        lvl = f["properties"].get("alter_leve") or 3
        g = shape(f["geometry"])
        polys = [g] if g.geom_type == "Polygon" else list(g.geoms)
        for dx in (-W, 0, W):
            for p in polys:
                pts = [(X(c[0]) + dx, Y(c[1])) for c in p.exterior.coords]
                od.polygon(pts, fill=(230, 80, 50, int(16 + lvl * 10)))
    img = Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")
    img.save(os.path.join(OUT, "texture.jpg"), quality=87)
    # favicon: crop around Amarthie spiral (site centre)
    fav = img.crop((int(X(-72)), int(Y(78)), int(X(92)), int(Y(-48)))).resize((256, 256))
    fav.save(os.path.join(OUT, "favicon.png"))
    info = {"bounds": [-180, -90, 180, 90], "generated_from": "PostGIS wizecosm_NAS.wizemap (QGIS WizeCosmMapQGIS.qgz 2025-10-26), export 2026-12-15",
            "continents": list(cont_shapes.keys()), "pays": [f["properties"]["name"] for f in pays_out]}
    json.dump(info, open(os.path.join(OUT, "info.json"), "w"), ensure_ascii=False, indent=1)
    print("build_map_data done ->", OUT)
    print("continents:", list(cont_shapes), "| pays:", len(pays_out), "| capitales:", len(cap_out))

if __name__ == "__main__":
    main()
