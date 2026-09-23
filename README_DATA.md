# Modèle, transformation et qualité des données

## Pourquoi le modèle est factorisé

La source canonique n’enregistre plus la même parenté dans chaque fiche. Elle
distingue les identités (`entities`, `narrative_groups`) des faits relationnels
(`nuclear_families`, `consorts`, `siblings`). Une déclaration source est donc
écrite une fois, avec sa citation, puis projetée dans tous les sens de lecture
nécessaires à l’application.

Cette structure réduit la duplication, rend les contradictions comparables et
évite qu’une correction soit appliquée à un côté de la relation seulement.

## Les identités

Une entité porte un `id` stable, des noms et slugs localisés et, si nécessaire,
un couple d’alias directionnels :

- `alter_target` relie l’identité canonique à une forme narrative ;
- `alter_self` relie cette forme à l’identité canonique ;
- les deux déclarations doivent être réciproques ;
- une forme `alter_self` n’est pas utilisée comme participant relationnel.

Un groupe narratif possède lui aussi un ID, des labels et des slugs stables.
Ses membres peuvent être précisés dans une déclaration : le read model conserve
alors le groupe comme nœud et expose aussi les arêtes utiles entre individus.

## Trois types de faits

| Déclaration | Participants | Relations dérivées |
| --- | --- | --- |
| `nuclear_families` | `parents`, `children` | parent→enfant, fratries entre enfants, consorts entre parents |
| `consorts` | `partners` | relation non orientée de consorts |
| `siblings` | `members`, `from` optionnel | relation non orientée de fratrie ; `from` garde le contexte |

Un participant simple référence une `entity` ou un `group`. `one_of` exprime
plusieurs candidats possibles sans choisir arbitrairement l’un d’eux.

Le contrat détaillé et ses limites figurent dans
[`docs/yaml-contract.md`](docs/yaml-contract.md).

## Projection vers les read models

La production suit deux étapes :

1. projection des faits factorisés vers les relations perçues par chaque nœud ;
2. expansion et déduplication des arêtes destinées aux consommateurs.

Deux vues coexistent :

- `relations` : arêtes entité↔entité, conservées pour les consommateurs
  historiques et les ego-graphs simples ;
- `extended_relations` : arêtes typées `entity` / `group`, utilisées pour ne
  plus aplatir les collectifs dans le HoloGraph.

Les relations orientées (`parent`) conservent leur sens. Les relations
`sibling` et `consort` utilisent une paire canonique afin que A–B et B–A soient
dédupliquées.

## Consensus, incertitude et provenance

Le consensus de sortie est tri-état :

- `true` : les déclarations retenues convergent ;
- `false` : elles décrivent une version non consensuelle ;
- `null` : plusieurs déclarations aboutissent à la même arête avec des statuts
  opposés.

`one_of` produit des arêtes candidates marquées comme incertaines et conserve
les autres candidats dans `alternative_group_ids`. Les citations sont nettoyées
et dédupliquées sur auteur, œuvre, passage et statut de consensus, puis exposées
dans `source_texts`.

## Qualité

Le chemin d’écriture de l’Inspector privé comporte 21 gardes explicites. Elles
couvrent notamment la forme des participants, les IDs et slugs, l’intégrité
référentielle, les collisions entre entités et groupes, les alias réciproques et
les combinaisons d’incertitude non prises en charge.

La référence publique ajoute une liste nommée de
[16 règles](src/mythoskolis_pipeline/validation.py) reproductibles sur
l’exemple : cardinalités, provenance obligatoire, couverture après projection
et invariants d’alias compris.

Les 29 tests publics ciblent les cas qui expliquent le mieux le modèle et les
écritures locales du démonstrateur. Les 137 tests de production exécutés
le 24 septembre 2026 (12 fichiers Vitest) couvrent en plus la projection JavaScript, la recherche,
la résolution d’homonymes, les groupes narratifs et les interactions de
l’ego-graph.

## Statut de l’implémentation Python

[`src/mythoskolis_pipeline/`](src/mythoskolis_pipeline/) est une
**implémentation de référence**, pas le code exécuté par le site. Elle reproduit
les invariants et transformations publiables sur un corpus synthétique ; elle
ne cherche ni la compatibilité octet pour octet avec le JavaScript privé, ni le
rendu propriétaire du HoloGraph.
