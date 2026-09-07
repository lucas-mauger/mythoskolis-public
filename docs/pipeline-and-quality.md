# Pipeline et qualité

## Chaîne de production auditée

1. `data/genealogie.yaml` contient les identités et faits factorisés.
2. `projectFactorizedGenealogieData` dérive les relations visibles par chaque
   nœud.
3. le générateur normalise les identités, développe les groupes et alternatives,
   nettoie les citations puis déduplique les arêtes ;
4. `public/data/genealogie.json` expose la vue moderne et
   `genealogie_new.json` maintient la compatibilité ;
5. `predev` et `prebuild` exécutent la génération avant que l’application ne
   consomme les données.

Le read model contient 4 086 arêtes entité↔entité et 4 421 arêtes étendues au
moment de l’audit. La différence correspond aux relations qui gardent un groupe
narratif comme extrémité explicite.

## Contrôles de production

Le YAML Inspector valide avant écriture :

- présence et unicité des IDs ;
- présence des slugs ;
- absence de collision entre entités et groupes ;
- forme et cardinalité de `one_of` ;
- existence de chaque entité, groupe et membre référencé ;
- interdiction d’utiliser une forme `alter_self` comme participant ;
- existence et réciprocité des alias ;
- combinaisons non prises en charge par la projection.

Il recalcule ensuite la projection, enregistre le YAML et le JSON projeté, puis
conserve un historique restaurable limité à 50 états. Le bouton « Check YAML »
présente les problèmes avant sauvegarde.

## Tests et CI

Le dépôt de production contient 93 cas Vitest répartis entre :

- les transformations et la déduplication ;
- les groupes narratifs et leurs membres ;
- l’incertitude et le consensus ;
- les slugs localisés et les homonymes ;
- la recherche éditoriale et HoloGraph ;
- le calcul des dispositions de l’ego-graph.

L’audit a relevé une limite : la CI privée exécute le formatage et le build,
mais pas explicitement `npm test`. Le build couvre bien la génération et les
schémas Astro, mais l’ajout de `npm test` au workflow privé reste recommandé.

## Référence publique

La vitrine applique 16 règles nommées. Son workflow exécute 24 tests, valide le
YAML, régénère le JSON dans `/tmp` et vérifie que l’artefact versionné est
identique. Les métriques sont imprimées par `scripts/audit_metrics.py`.

Cette référence est volontairement plus petite que la production, mais elle
rend visibles les mêmes décisions structurantes et échoue explicitement sur ce
qu’elle ne sait pas représenter.
