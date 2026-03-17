# Contrat YAML

## Forme d'entrée

La source de vérité est un document YAML dont la racine contient un tableau `entities`.

```yaml
entities:
  - id: ciel
    name:
      display_fr: Ciel
      display_en: Sky
    slug:
      - default: ciel
        en: sky
    relations:
      children:
        - ids:
            - orage
            - aube
          consensus: true
          sources:
            - author: Demo corpus
              work: Book I
              passage: 1-3
      consorts:
        - id: terre
          consensus: true
          sources:
            - author: Demo corpus
              work: Book I
              passage: 1-2
```

## Champs requis et optionnels

### Entité

| Champ | Requis | Remarque |
| --- | --- | --- |
| `id` | oui | identifiant stable |
| `name` | recommandé | chaîne simple ou objet localisé |
| `slug` | recommandé | chaîne simple, objet localisé ou tableau localisé |
| `alter_self` | optionnel | relie une variante à son entité d'origine |
| `alter_target` | optionnel | relie l'entité d'origine vers une variante |
| `relations` | optionnel | blocs de relations par famille |

### Entrée de relation

| Champ | Requis | Remarque |
| --- | --- | --- |
| `id` ou `ids` | oui | une cible unique ou plusieurs cibles groupées |
| `consensus` | optionnel | vaut `true` par défaut |
| `sources` | recommandé | liste des citations conservées en sortie |
| `uncertain` | optionnel | incertitude bilatérale, documentée symétriquement |
| `uncertain_target` | optionnel | candidates alternatives côté cible |
| `uncertain_self` | optionnel | candidates alternatives côté source |

### Compatibilité historique

Le transformeur public conserve aussi deux alias historiques :

| Champ | Statut | Interprétation |
| --- | --- | --- |
| `one_of` | héritage | interprété comme alias de `uncertain` |

Le dépôt privé actuel utilise surtout `uncertain_target` et `uncertain_self` dans la donnée YAML, pour quelques cas limites. En revanche, le code de l'inspecteur et du transformeur garde explicitement la prise en charge de `uncertain`, et replie `one_of` vers cette forme bilatérale.

### Citation de source

| Champ | Requis | Remarque |
| --- | --- | --- |
| `author` | recommandé | métadonnée de citation |
| `work` | recommandé | métadonnée de citation |
| `passage` | recommandé | accepte aussi une forme localisée `fr|en` |
| `consensus` | optionnel | surcharge locale au niveau de la source |

## Forme de sortie

Le JSON généré contient deux tableaux à la racine :

```json
{
  "entities": [],
  "relations": []
}
```

Chaque relation de sortie porte :

- `source_id`
- `target_id`
- `type`
- `consensus`
- `source_texts`

## Pourquoi ce contrat a cette forme

Ce contrat est optimisé pour l'édition et la maintenance :

- les cibles groupées gardent le YAML compact
- les citations restent au plus près de la déclaration qu'elles justifient
- l'ambiguïté est exprimée structurellement plutôt que par une note libre
- la sortie JSON reste simple parce que le travail complexe est concentré dans la transformation
