# Périmètre public

## Publié

- contrat du YAML factorisé actuel ;
- jeu de données fictif de huit entités et un groupe ;
- deux récits sources entièrement fictifs ;
- Inspector public local limité à ce jeu et à ces récits ;
- implémentation Python de référence ;
- artefact JSON généré ;
- règles de validation, tests et CI ;
- métriques agrégées et matrice de preuves ;
- capture du HoloGraph et storyboard de l’Inspector.

## Volontairement privé

- corpus généalogique et éditorial complet ;
- textes sources et registre bibliographique de production ;
- médias et assets du site ;
- application Astro et code du HoloGraph ;
- YAML Inspector de production, serveurs et outils internes de maintenance ;
- fichiers d’environnement et données de développement.

La capture publiée est dérivée d’une démonstration réelle de l’interface. Elle
ne donne accès ni aux médias originaux ni au code de rendu.

## Statut du code public

Le Python et l’Inspector local sont des implémentations de démonstration, non
des exports du code de production. Ils reproduisent le contrat et les
invariants publiables sur un corpus fictif ; toute différence connue est
documentée au lieu d’être masquée.

Le dépôt n’accorde pas de licence d’utilisation implicite. Voir
[`LICENSE`](../LICENSE).
