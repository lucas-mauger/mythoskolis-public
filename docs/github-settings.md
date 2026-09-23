# Réglages GitHub recommandés

État historique contrôlé via l’API GitHub le 7 septembre 2026. Le 24 septembre,
`public_v2` reste la branche par défaut distante (`1895eea`) ; `test` est à
`22dd43a`. La branche locale préparée pour publier la vitrine est `vitrine`.
Après son push et la vérification de sa CI, la définir comme branche par défaut
dans les réglages GitHub : le lien ordinaire du dépôt affichera alors la refonte.
Aucun push ni changement de réglage n’a été effectué dans cette passe.

Les réglages de présentation distants n’ont pas été modifiés : le client authentifié GitHub (`gh`) n’est pas
installé dans l’environnement d’audit. L’historique de `public_v2`, en revanche,
a été assaini après autorisation explicite du propriétaire.

## Valeurs exactes

- **Description** : `Vitrine data de Mythoskolis : modèle factorisé, provenance, validations et projection YAML → graphes JSON.`
- **Homepage** : `https://mythoskolis.com`
- **Topics** : `analytics-engineering`, `astro`, `data-modeling`,
  `data-pipeline`, `data-quality`, `genealogy`, `greek-mythology`, `json`,
  `knowledge-graph`, `python`, `static-site`, `tailwindcss`, `typescript`,
  `yaml`
- **Branche par défaut au 7 septembre** : `public_v2`. La décision de septembre 24 prépare `vitrine` comme nouvelle branche par défaut.

La description distante actuelle est `Dépôt public du site mythoskolis.com ;
sans module HoloGraph propriétaire`, la homepage est vide et la licence GitHub
est `null`. Les topics actuels couvrent surtout le site et la mythologie, mais
pas Python, la qualité ou le pipeline data.

Au 7 septembre, le workflow versionné écoutait `main` et `public_v2`.
Le workflow préparé le 24 septembre cible les poussées `vitrine`, `test` et
`feature/**`, et les PR vers `vitrine`. Les sept runs
distants visibles sont d’anciens échecs déclenchés sur `main` les 6 et 7 janvier
2026 ; `public_v2` ne déclenchait jusque-là aucun run.

## Taille et assainissement de l’historique

Les paragraphes ci-dessous retracent la procédure envisagée le 7 septembre.
**Ne pas exécuter le push forcé ni la suppression de branche qui y sont décrits**
dans la présente bascule : `vitrine` garde sa lignée assainie, l’ancien
`public_v2` reste archivé et aucun historique distant n’est réécrit. Son ancien
contenu peut toujours être consulté tant que la branche historique existe.

Avant la refonte, la branche était minuscule : 24 fichiers suivis, environ
0,077 MiB. Le pack Git local faisait pourtant 197,76 MiB, cohérent avec les
202 194 Ko alors annoncés par l’API GitHub.

Cause établie avec `git rev-list --objects --all` et `git cat-file` : l’historique
du dépôt public partage l’ancienne lignée du projet privé et conserve environ
149,3 Mo de blobs sous `public/` et 194,6 Mo sous `node_modules/` (tailles non
compressées, catégories distinctes). Les plus gros objets sont des vidéos,
images, binaires TypeScript/esbuild et dépendances Windows.

Ce n’est pas seulement un problème de poids : des objets historiques encore
récupérables contiennent notamment l’ancien corpus `data/genealogie.yaml`, des
JSON générés, les inspecteurs et du code client HoloGraph. La branche de travail
refondue n’en republie aucun, mais leur présence antérieure constitue une
exposition déjà existante du dépôt public. Un scan léger des noms de fichiers et
des motifs usuels n’a révélé aucun secret manifeste hors dépendances ; il ne
remplace pas un audit spécialisé de tous les blobs.

Après autorisation explicite, `public_v2` a été remplacée localement par un
commit racine neuf contenant uniquement la vitrine assainie. Le push doit être
réalisé avec `--force-with-lease` et l’ancien SHA distant comme garde : une mise
à jour concurrente interrompra ainsi l’opération au lieu d’être écrasée. La
branche distante historique `2026-01-07` devra ensuite être supprimée ; elle
conserve sinon l’ancienne lignée même après le remplacement de `public_v2`.
L’ancienne référence locale `origin/main` était périmée et n’existe plus sur le
distant. Les deux opérations distantes restantes sont en attente d’une
authentification GitHub dans l’environnement.

Les clones existants conservent leur ancienne copie et doivent être reclonés ou
réalignés explicitement. GitHub peut également conserver temporairement des
objets inaccessibles dans ses caches ; l’absence de secret manifeste ne rend pas
inutile une demande de purge au support si une donnée sensible est identifiée
ultérieurement. La taille affichée par l’API peut mettre du temps à être
recalculée.
