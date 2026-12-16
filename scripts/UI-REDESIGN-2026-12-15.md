# WizeCosm — UI deep analysis & redesign (2026-12-15)

Benchmarks consulted online: official/flagship sites and reference fan tools for
**Lord of the Rings, Dune (+ Dune: Awakening), Foundation (Apple TV+), MMORPGs
(WoW, Guild Wars 2, FFXIV, MapGenie/WoWMap), Elden Ring, Baldur's Gate 3**,
plus worldbuilding-site practice (World Anvil, FantasyWB).
Implementation lives in `scripts/build_site.py` (CSS, page + homepage templates)
and `scripts/map_template.html` — `site/` is generated, never hand-edit it.

## 1. What the best sites do (per universe)

### Lord of the Rings — the map *is* the site
- lotrproject.com, mapmiddleearth.com, ardacraft.me/map: one painted continent,
  every place clickable; a marker opens a card ("what happened here, which
  books, which journeys pass through") → full place page.
- **Journeys as first-class objects**: "Play the story" / follow Frodo; paths
  filterable by character and by book/year. Timeline and map are synced
  (LotrProject timeline pins events on the map).
- Search knows **aliases** (Imladris → Rivendell, Khazad-dûm → Moria);
  **measure tool** (distance in miles/km on a to-scale grid).
- Layer panel grouped by type/region/race with counts; canon vs conlore
  (fan-created) places clearly badged (ArdaCraft).
- Tone: "Welcome, traveller… Begin with Middle-earth →" — a guided on-ramp,
  framed maps, stats in numbers ("156 place pages, 9 journeys, ~400 events").

### Dune — restraint, materiality, environment drives the UI
- dunemovie.com / Dune: Awakening: monumental scale, near-empty dark
  поверхностей, one accent colour per world (sand/ochre on Arrakis).
  Territory Studio's screen work for Dune/Foundation: interfaces feel
  **made, worn, analogue** — "suppress the digital, find beauty in restraint".
- The world is dangerous and ecological: shade, storms, worms are communicated
  by the map itself. Cartography is a fantasy job (survey probe, Sinkcharts,
  maps that change weekly after the Coriolis storm = a *living* document).
- Character/houses presented as **factions with sigils and territory**, not
  text biographies.

### Foundation (Apple TV+) — sacred geometry on cosmic charcoal
- tv.apple.com/marketing + Imaginary Forces titles: warm **imperial gold used
  sparingly** on deep charcoal (gold's power = scarcity), cool slate-blue for
  distance/depth, **Cinzel capitals** for inscriptions/dynasties.
- The Prime Radiant: nested gold geometry, spiralling particles — knowledge
  staged as a relic you contemplate. Brutalist monoliths (Trantor, the Vault):
  one simple enigmatic object > decoration.
- Apple-grade hierarchy: huge display type, tiny letterspaced eyebrows,
  generous void, zero clutter per screen.

### MMORPGs — the searchable, filterable codex
- worldofwarcraft.com: video/hero masthead, "Latest Updates" feed first,
  **"Begin Your Adventure"** as the primary CTA, modular tiles.
- MapGenie / WoWMap / GW2 maps: left filter panel grouped by category with
  **counts**, Show All/Hide All, typeahead search, fly-to on select,
  zoom-dependent labels, clustering at low zoom, checklist progress ("x% seen").
- GW2's map is the genre benchmark (MassivelyOP): zoom from continent to
  street in one scroll; WoW: fog-of-war discovery.
- FFXIV UI lessons (Murasawa): componentised widgets, accessibility as a
  pillar (gamepad/focus order), search that never misunderstands server vs
  local data. WoW UI redesign case studies: **centre = vital now, edges =
  detail**; cluster by time-sensitivity; cut cognitive load.
- Codex/lore libraries: entry = portrait + overview + key facts + research
  level (how much you still have to learn).

### Elden Ring + Baldur's Gate 3 (bonus references)
- Elden Ring official site: gold-on-black, lore delivered as **prose fragments**
  ("The Golden Order has been broken"), grace = guided path through the world.
- BG3 (Larian): storm-blue-black panels stepped in tone, **bronze rules that
  fade at the ends**, diamond-cut buttons, corner studs, ember glow reserved
  for hover/focus, calligraphic gold serif for names/dialogue vs clean sans
  for stats. Character cards: portrait + Class/Race/Subrace/Skills/Background
  chips + one-paragraph hook.

### Worldbuilding-site practice (World Anvil / FantasyWB)
- Homepage = appetiser, not encyclopedia: short paragraphs, primer first,
  interactive map embedded in the homepage.
- Two fonts max (display + reading), small palette pulled from the world,
  one strong image per page, texture only lightly under a plain text area.
- Menu ≤ 5–6 links; **"Start reading / chapter one" one click away**;
  fast on phones.

## 2. Audit of the current WizeCosm site (verified on the live build)

Strengths to keep: Cinzel + Alegreya dark-gold identity (already
Foundation/BG3-adjacent), real interactive globe + Leaflet map, 182 curated
pages, character portraits, relative links (works under /WizeCosm/).

Defects, by impact:
1. Homepage dumps the whole README — **including the QGIS/PostGIS/Dagster
   technical section and `[web:xx]` citation junk — before any navigation**,
   with a duplicated `<h1>`. First screen reads as documentation, not a world.
2. Content pages: no search, no breadcrumbs, no table of contents, no
   prev/next — a 182-page encyclopedia that can only be browsed linearly.
3. Section cards are bare "Name — N pages"; character cards are portrait +
   name only (no hook, no chips). No story path is offered ("start here").
4. Map: search is a `<select>` dropdown (no typeahead), layer checkboxes have
   no counts, no legend/compass/scale, no measure tool, info panel has no
   related places. Globe auto-rotates with no `prefers-reduced-motion` guard.
5. Accessibility/SEO basics missing everywhere: no skip link, no
   `:focus-visible`, no `aria-current`, no meta description / Open Graph tags
   (shares render blank), images eagerly loaded, mobile nav wraps awkwardly.

## 3. Design system adopted (v2, in the generators)

Tokens: `--void/--cosmos/--panel` stepped darks, imperial gold (--gold2) used
**sparingly**, Cosm cyan for links/interactive, front-zone ember red only for
danger. Fading bronze rules (BG3), chamfered/diamond-cut primary buttons,
ember particles on the hero only (Foundation titles), subtle grain.

Pages get: skip link, sticky blurred header with active item, breadcrumbs,
collapsible **Sommaire** (h2/h3 anchors), reading-progress bar, prev/next
within the section, meta/OG tags from the article's first paragraph,
lazy images, gold focus rings.

Homepage becomes: hero (particles + dual CTA *Carte du monde* / *Commencer
par la Préface*) → live stats strip → 3-pillar primer (Cosm · Yamé/Gamé ·
Zones de front) → story path (Préface → Phase 1–4 → Arc 1) → enriched section
cards → character cards → **search with section chips, result count and `/`
shortcut** → full presentation + technical notes demoted into a collapsed
"Présentation & coulisses" block (nothing deleted, hierarchy fixed).

Map gets: typeahead search (`<datalist>`), per-layer counts, Show/Hide all,
clickable legend, compass rose, fly-to, **measure tool** (honest units:
degrees of the equirectangular grid until a km scale is canon), "Lieux
proches" in the info panel, pulsing capitale markers, reduced-motion respect.

## 4. Roadmap (P2, not in this pass)
- Journey trails on the map (Arc 1 route, LOTR-style "play the story") and
  timeline↔map sync (LotrProject pattern) — data from `02 - TimeLine`.
- Canon/brouillon badges on cards (ArdaCraft conlore pattern; the builder
  already flags auto-collected drafts with `.prop`).
- Character faction/race chips parsed from vault frontmatter (BG3 sheet).
- "Codex complété : x%" reading progress stored locally (MMO codex pattern).
- Generated OG image per section; per-continent map zooms (GW2-style
  continent→region→city).

## 5. Reuse for the other sites (homelab service-map, etc.)
Transfer verbatim: stepped dark panels + one scarce accent, letterspaced
eyebrows, chips with counts, search-first with `/` shortcut and result
counts, fading bronze rules, `:focus-visible` + skip link + reduced-motion,
meta/OG tags. The service-map already has eyebrow/chip/gradient foundations;
applying tokens above is a restyle, not a rewrite.

## Sources (consulted 2026-12-15)
lotr.com · lotrproject.com/map + /timeline · mapmiddleearth.com ·
ardacraft.me/map · dunemovie.com · duneawakening.com (+ interactive maps:
dune.gaming.tools, MapGenie) · tv.apple.com Foundation · Imaginary Forces /
Territory Studio Foundation & Dune case studies · worldofwarcraft.com ·
wowmap.gg · gw2 map (buildop.app) · MassivelyOP map ranking ·
eldenring official site (Bandai Namco) · baldursgate3.game ·
blog.worldanvil.com (homepage tips) · fantasywb.com (fantasy site design) ·
designingmaps.com (fantasy cartography) · academy.worldanvil.com (map-making).
