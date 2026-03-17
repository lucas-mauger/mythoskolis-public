# Modèle de domaine

## Idée générale

Mythoskolis modélise la mythologie comme un petit knowledge graph plutôt que comme un simple catalogue.

Le graphe s'organise autour de :

- nœuds d'entités
- relations typées
- citations de sources
- métadonnées de consensus et d'incertitude

## Entité

Une entité est le nœud stable utilisé dans tout le pipeline.

Champs principaux :

- `id` : identifiant canonique du graphe
- `slug` : identifiant public pour l'affichage ou le routage
- `name` : libellé lisible
- `alter_self` / `alter_target` : gestion d'alias ou de formes alternatives

## Relation

Familles de relations prises en charge :

- `parents`
- `children`
- `siblings`
- `consorts`

Le format d'entrée stocke les relations du point de vue de l'entité courante. Le pipeline les réécrit ensuite en arêtes de graphe :

- `parents` devient des arêtes `parent` du parent vers l'enfant
- `children` devient des arêtes `parent` de l'entité courante vers l'enfant
- `siblings` est traité comme une relation non orientée
- `consorts` est traité comme une relation non orientée

## Citation de source

Chaque relation peut conserver une ou plusieurs citations :

- `author`
- `work`
- `passage`
- éventuellement des métadonnées de groupe après transformation

La provenance fait partie du modèle. Ce n'est pas une note ajoutée après coup.

## Gestion de l'ambiguïté

Le modèle garde explicitement l'ambiguïté via quatre mécanismes :

### Cibles groupées

Une déclaration peut viser plusieurs cibles avec `ids`.

### Consensus tri-état

- `true` : relation consensuelle
- `false` : relation uniquement disputée
- `null` : relation soutenue par des sources mixtes

### Incertitude

- `uncertain` : incertitude bilatérale, attendue de façon symétrique dans la relation et sa contrepartie
- `uncertain_target` : une ou plusieurs cibles alternatives sont possibles
- `uncertain_self` : une autre entité peut être la véritable entité source

L'inspecteur YAML distingue donc trois cas :

- incertitude bilatérale via `uncertain`
- incertitude portée sur l'autre côté via `uncertain_target`
- incertitude portée sur le côté source via `uncertain_self`

Le champ `one_of` reste accepté comme alias historique de `uncertain`.

### Alias d'entité

`alter_self` et `alter_target` relient deux formes d'une même entité tout en conservant un comportement directionnel dans le graphe.

## Vue conceptuelle

```text
Entité
  id
  slug
  name
  alter_self ?
  alter_target ?

DéclarationDeRelation
  id | ids
  consensus
  sources[]
  uncertain ?
  uncertain_target ?
  uncertain_self ?

ArêteDeGraphe
  source_id
  target_id
  type
  consensus
  source_texts[]
```
