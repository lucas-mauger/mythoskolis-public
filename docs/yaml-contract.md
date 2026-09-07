# Contrat YAML public

Ce contrat correspond au schéma factorisé actuellement utilisé comme source de
vérité en production. L’exemple est synthétique.

## Racine

```yaml
entities: []
narrative_groups: []
nuclear_families: []
consorts: []
siblings: []
```

## Identités

```yaml
entities:
  - id: aube
    name: {display_fr: Aube, display_en: Dawn}
    slug: {default: aube, en: dawn}
    alter_target: aurore
  - id: aurore
    name: {display_fr: Aurore, display_en: Aurora}
    slug: {default: aurore, en: aurora}
    alter_self: aube

narrative_groups:
  - id: fronts-orageux
    labels: {fr: Fronts orageux, en: Storm fronts}
    slug: {default: fronts-orageux, en: storm-fronts}
```

`id` et un slug exploitable sont obligatoires dans la référence publique. Un
alias doit exister, déclarer son inverse et ne pas servir directement de
participant relationnel lorsqu’il porte `alter_self`.

## Famille nucléaire

```yaml
nuclear_families:
  - parents:
      - entity: ciel
      - entity: terre
    children:
      - entity: aube
      - group:
          id: fronts-orageux
          members: [orage, eclair]
    sources:
      - author: Corpus de démonstration
        work: Registre A
        passage: D-001
        consensus: true
```

Cette déclaration produit les liens parent→enfant, les liens de fratrie entre
enfants et le lien de consorts entre parents. Un groupe reste un nœud du read
model étendu ; ses membres sont aussi exposés dans la vue entité↔entité.

## Alternative documentée

```yaml
parents:
  - entity: terre
  - one_of:
      - entity: ciel
      - entity: ether
```

`one_of` contient au moins deux entités candidates. La production ne projette
pas encore l’incertitude portant sur un groupe narratif ; la référence publique
rejette donc explicitement cette combinaison au lieu de la perdre.

## Relations autonomes

```yaml
consorts:
  - partners:
      - entity: aube
      - entity: vent
    sources: [...]

siblings:
  - members:
      - entity: orage
      - entity: vent
    from:
      - entity: ciel
    sources: [...]
```

`from` documente le contexte d’une fratrie partielle. Il est validé, mais ne
crée pas à lui seul une arête de parenté.

## Provenance et consensus

Chaque déclaration doit fournir au moins une citation exploitable dans la
référence publique : `author`, `work` ou `passage`. `consensus` vaut `true` par
défaut. Des déclarations contradictoires aboutissant à la même arête produisent
`null` après déduplication.

## Sortie

```json
{
  "entities": [],
  "narrative_groups": [],
  "relations": [],
  "extended_relations": []
}
```

`relations` ne contient que des entités. `extended_relations` ajoute
`source_kind` et `target_kind` afin de distinguer `entity` et `group`.

Le contrat complet démontré est le fichier
[`examples/data/demo-genealogy.yaml`](../examples/data/demo-genealogy.yaml).
