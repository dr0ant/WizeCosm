# LiveSync setup — NAS CouchDB `wizecosm` (2026-12-15)

Canonical vault: `~/Obsidian/WizeCosm` (Mac). Sync source unique : CouchDB NAS
`http://100.72.70.102:5984`, DB `wizecosm` (fraîche, vide au 2026-12-15).
L'ancien DB `obsidian-main-vault` est conservé intact sur le NAS (backup
`/volume1/homes/dr0ant/backups/obsidian_sync-20261215-230001/`) jusqu'à preuve
de sync du nouveau DB — ne pas le supprimer avant vérification.

## Première ouverture (à faire sur le Mac mini, Obsidian fermé jusque-là)
1. Ouvrir le vault `~/Obsidian/WizeCosm` dans Obsidian.
2. Le plugin Self-hosted LiveSync est déjà configuré (data.json, non synchronisé, non commité git).
3. Au premier démarrage, LiveSync propose l'action initiale : choisir **push local → distant**
   (le vault local fait foi ; le DB `wizecosm` est vide).
4. Vérifier ensuite le statut de sync (barre de statut) puis me le signaler :
   je contrôlerai côté NAS le `doc_count` du DB `wizecosm` (>0, sans attendre les ~5 800 docs de l'ancien DB).

## Autres appareils
- Cloner la même config LiveSync (URI/user/pass du NAS, DB `wizecosm`, E2EE désactivée,
  sans obfuscation de chemins) et choisir **pull** au premier sync.
- iCloud : ne plus utiliser le dossier iCloud `Documents/WizeCosm` pour écrire (gelé, archive).
  Sur iPhone/iPad, ouvrir un vault local synchronisé uniquement par LiveSync.

## Hors vault
- Archives Evernote brutes : `~/Obsidian/WizeCosm-archive-2026-12/` (non synchronisées, hors Obsidian).
