---
type: timeline
statut: révision chronologique appliquée au service NAS Timeline le 2026-12-16 (hybride temps profond, choix auteur) — à valider canoniquement
---
# Chronologie réconciliée — 2026-12-16

> Alignement entre le service NAS `wizecosm-timeline` (données Aeon 3, années 2677-38162 à l'origine) et ce vault. Échelle **hybride temps profond** choisie par l'auteur le 2026-12-16 : les ères profondes gardent leurs durées millénaires (mythique/civilisationnel), la séquence narrative (Guerre des Cosmers → Arc 6 → paix) est compressée en années consécutives réalistes. Service : http://100.72.70.102:8093 — script reproductible : `nas/wizecosm-timeline/reconcile_dates.py` (repo homelab).

## Diagnostic (avant révision)

- Arcs narratifs de 600 à 2 198 ans (Arc 1 « Le voyage de Hank » : 1 749 ans) alors que le vault enchaîne les arcs sur quelques années (ellipse de 15 ans, mort de Hank en fin d'Arc 1).
- Période « Union Yamé | Gamés contre Plénitude » : 14 544 ans, couvrant presque toute l'Ère 4.
- Dépassement d'ère : dernier item à 38162 pour une Ère 4 close à 37248 (item « Phase 12 » hors ère).
- « Grande Phase de recherche de puissance » : 505 ans, incompatible avec le renouvellement des gardiens tous les 40-50 ans (note [[Période  La désignation des 6 gardiens des pierres légendaires]]).
- « Appel du Vikthan » : 2 542 ans pour un éveil/appel.
- Les 34 Périodes du service avaient des résumés vides ; les notes vault n'avaient aucune propriété de dates. Désormais liés par `timeline_id` dans le frontmatter.

## Décisions appliquées

- **Ères 1-3 inchangées** (2677→20423) : durées civilisationnelles/mythiques cohérentes ; la fondation de Garock « il y a plus de 20 000 ans » ([[Les Nains]]) reste compatible (présent ≈ 21390).
- **Ère 4** : début inchangé (20423), fin ramenée à **21390** (dernier item). La séquence narrative 21348→21390 : Guerre des Cosmers (2 ans) → Phase 1 → **ellipse de 15 ans** (Phase 2, 21351-21366 ; cf. [[Période  Union Yamé Gamé contre Plénitude]] : « Pendant 15 ans les pierres légendaires et Paléisto ne furent qu'un mauvais souvenir ») → pluie d'étoiles → union Yamé/Gamé contre Plénitude (21366-21388) → Arcs 1 à 6 consécutifs (1-2 ans chacun) → paix des peuples unis (21388-21390).
- **Appel du Vikthan** : 13247-13347 (100 ans) en clôture d'Ère 1.
- **Grande Phase de recherche** (4.2.10) : 20803-20833 (30 ans).
- Résumés des Périodes/Ères du service enrichis depuis les notes vault ; propriétés `debut`/`fin`/`duree_ans` ajoutées aux notes Ères/Périodes.

## Changements item par item (68)

| Item | Type | Avant | Après | Motif |
|---|---|---|---|---|
| Appel du Vikthan | Periode | 10805-13347 | 13247-13347 | Eveil/appel ponctuel en fin d'Ere 1; 2542 ans irreel meme en temps profond (l'Ere 2677-13347 est conservee). |
| 04 - Ere des Cosmers | Ere | 20423-37248 | 20423-21390 | Fin d'ere alignee sur le dernier item (Fin de l'ere Yame|Game); l'ancien ecart 37248/38162 est supprime. |
| Grande Phase de recherche de puissance et de renommée | Event | 20803-21308 | 20803-20833 | Une 'grande phase' de 505 ans contredit le turnover des gardiens (40-50 ans, note vault); ramenee a 30 ans. |
| 4.4 - Guerre des Cosmers | Periode | 21348-21349 | 21348-21350 | Ancrage conserve (21348); guerre portee a 2 ans. |
| 01-  Phase 1 - Fin de la guerre fin du cauchemar | Arc | 21366-21367 | 21350-21351 |  |
| 4.5 - Union Yamé | Gamés contre Plénitude | Periode | 21367-35911 | 21366-21388 | L'union contre Plenitude nait de la pluie d'etoiles + decouverte de l'archipel (Arc 1, note vault) et tient jusqu'a la paix finale; pas 14 544 ans. |
| 010 - Arc 3 - Croisade & Noirceur | Arc | 27510-28030 | 21376-21378 |  |
| 011 - Phase 8 - Phenix Noir | Arc | 28030-28639 | 21378-21379 |  |
| 012 - Arc 4 - Retour en îles emergées | Arc | 28639-30177 | 21379-21381 |  |
| 013 - Phase 9 - La conquète de Plénitude | Arc | 30177-31036 | 21381-21382 |  |
| 014 - Arc 5 - Une alliance | Arc | 31036-32853 | 21382-21384 |  |
| 015 - Phase 10 - Histoire & légendes du passé | Arc | 32853-33372 | 21384-21385 |  |
| 016 - Arc 6 - Guerre finale | Arc | 33500-35698 | 21385-21387 |  |
| 017 - Phase 11 - Sacrifices & pertes | Arc | 35698-36347 | 21387-21388 |  |
| 02 - Phase 2 - Fray une contrée paisible | Arc | 21581-21583 | 21351-21366 | Ellipse de 15 ans du vault (Globale TimeLine bloc C; note Periode Union: 'Pendant 15 ans...'). |
| 03 - Phase 3 - Pluie d'étoiles | Arc | 21792-21792 | 21366-21366 |  |
| 04 - Phase 4 - Un voyage en vue | Arc | 22015-22015 | 21366-21368 |  |
| 05 - Arc 1 - Le voyage de Hank | Arc | 22015-23764 | 21368-21370 | Les arcs sont consecutifs dans le vault (Hank meurt en fin d'Arc 1, ellipse 15 ans avant); expeditions en 2 ans. |
| Voyage vers les îles émergées | Event | 22015-22015 | 21368-21368 |  |
| Introduction de l'équipage Gamé | Event | 22629-22629 | 21370-21370 |  |
| Rencontre des équipages Yamé / Gamé | Event | 22713-22713 | 21370-21370 |  |
| Apparition de Plénide dans le conflit | Event | 22784-22785 | 21370-21370 |  |
| Fight Moal vs Hank & Fuite de l'alliance Y/G | Event | 22873-22873 | 21370-21370 |  |
| Flash back Fray: Ôko, Taneï,Jeanne | Event | 22067-22067 | 21368-21368 |  |
| Arrivée & Découverte de l'Archipelle Emergée | Event | 22126-22127 | 21368-21368 |  |
| Installation de l'avant poste Yamé + Exploration de l'île | Event | 22198-22198 | 21369-21369 |  |
| Introduction d'une expédition Yamé / Point de vue Gamé | Event | 22248-22248 | 21369-21369 |  |
| Expéditions Yamé | Event | 22332-22332 | 21369-21369 |  |
| Expéditions Gamé | Event | 22410-22410 | 21369-21369 |  |
| Point sur une réunion Politique en Amarthie | Event | 22494-22494 | 21369-21369 |  |
| Retour Expédition Yamé sur Îles aux créatures de Cosm + Loup 3 queues | Event | 22570-22570 | 21370-21370 |  |
| 06 - Phase 5 - Voyage funeste | Arc | 23764-23764 | 21370-21371 |  |
| Arrivée mouvementé en Aldisil | Event | 23764-23764 | 21370-21370 |  |
| Liséa & le Conseil D'Helboug | Event | 23831-23831 | 21370-21370 |  |
| Retour de l'équipage Yamé vers Glothäm | Event | 23890-23890 | 21371-21371 |  |
| Point de vue Jeanne, Öko, Taneï | Event | 23949-23949 | 21371-21371 |  |
| Enterrement de Hank | Event | 24060-24060 | 21371-21371 |  |
| 07 - Phase 6 - Trois destins | Arc | 24078-25417 | 21371-21373 |  |
| Disparition de Öko | Event | 24060-24060 | 21371-21371 |  |
| Point de vue Öko | Event | 24167-24167 | 21372-21372 |  |
| Culte de la lumière et Armée des flammes recrute Jeanne | Event | 24272-24272 | 21372-21372 |  |
| Première mission de Jeanne | Event | 24382-24382 | 21373-21373 |  |
| Taneï et l'entrainement pour devenir Cosmer | Event | 24563-24563 | 21373-21373 |  |
| 08 - Arc 2 - Tournois des Cosmers | Arc | 25418-26852 | 21373-21374 |  |
| Le tournois des Cosmers | Backstory | 25417-25417 | 21373-21373 |  |
| Grande fête des nouvelles recrues  pendant ce temps l'enquête continue dans les sous-sols de l'arène. | Event | 26263-26263 | 21373-21373 |  |
| Introduction des deux Challengers du MLC Irisio & Aïbnus | Event | 26334-26334 | 21374-21374 |  |
| Annonce des combats du MLC  Bhaus vs Irisio & Ydris vs Aïbnus. | Event | 26410-26410 | 21374-21374 |  |
| Combat Irisio vs Bhaus | Event | 26468-26468 | 21374-21374 |  |
| Combat Aïbnus vs Ydris | Event | 26537-26537 | 21374-21374 |  |
| MLC sur la piste de Safiya | Event | 26612-26612 | 21374-21374 |  |
| Le Tournois du MLC | Event | 26692-26692 | 21374-21374 |  |
| Un combat entre Ydris et Bhaus est réclamé par le peuple. ainsi le combat commence entre le TOP 1 et le TOP 2 du MLC | Event | 26756-26756 | 21374-21374 |  |
| Combat Ydris vs Bhaus - En fin de combat les deux Cosmers s'éfondrent . sans vaincoeur apparent | Event | 26852-26852 | 21374-21374 |  |
| MLC découvre l'oeuvre d'Hapotschy pour absorber le Cosm du Tounois | Event | 26961-26961 | 21374-21374 |  |
| Ouverture de l'Arc sur Plénitude | Event | 25498-25498 | 21373-21373 |  |
| Le MLC ainsi que les gardes tentes d'arrêter Hapotschy en fuit mais sans succes. ce dernier accompagné des membres de Kritia prennent la fuite. | Event | 27036-27036 | 21374-21374 |  |
| Réussite de Plan de Paléisto - Point de vue Plénitude | Event | 27121-27121 | 21374-21374 |  |
| Départ en Mission du MLC | Event | 25498-25498 | 21373-21373 |  |
| Point politique à Glothäm Y|G | Event | 25633-25633 | 21373-21373 |  |
| Point de Vue Jeanne-Taneï-Öko | Event | 25856-25856 | 21373-21373 |  |
| Début des Epreuves du Tournois | Event | 25966-25966 | 21373-21373 |  |
| Les  épreuves & combats du Tournois | Event | 26053-26053 | 21373-21373 |  |
| Finale du Tournois des nouvelles recrues Cosmer | Event | 26124-26124 | 21373-21373 |  |
| Les rangs des nouvelles recrues sont annoncées + explication du system de rang Cosmer | Event | 26183-26183 | 21373-21373 |  |
| 09 - Phase 7 - Elevation & conflits | Arc | 27121-27510 | 21374-21376 |  |
| 4.6 - Fin de l'ère Yamé | Gamé, Paix des peuples unis | Periode | 36347-38162 | 21388-21390 | Paix/reglement en 2 ans apres Phase 11; fixe aussi le depassement d'ere (finissait en 38162 pour une ere close a 37248). |
| 018 - Phase 12 - Révélations & origine du Cosm | Event | 38162-38162 | 21388-21388 |  |

## Conflits restants (non tranchés, inchangés)

- **Pluie d'étoiles** : la timeline utilise l'incident récent (bloc C, après l'ellipse) ; l'événement primordial du bloc B (« près de deux millénaires ») reste à arbitrer — deux pluies distinctes ou réemploi du nom ?
- **Émergence de l'Archipel** : amplificateur de la Grande Guerre (bloc B) contre découverte d'Arc 1 (bloc C).
- **« Abandon des temples des Gardiens »** (item 32) : aucun résumé vault à ce jour (la note « Création des temples » ne doit pas être réutilisée).
- Personnages/Lieux/Powers (233 items) restent non datés des deux côtés : à enrichir au fil des fiches (âges, dates de naissance/mort) plutôt qu'inventer.
