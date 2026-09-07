# Modèle de domaine

Mythoskolis sépare les identités des faits qui les relient.

## Nœuds

- Une `entity` représente une identité individuelle stable.
- Un `narrative_group` représente un collectif nommé qui doit rester visible
  comme tel dans l’interface.
- Les deux partagent une identité technique, un libellé et un slug, mais leurs
  espaces d’IDs ne doivent jamais entrer en collision.

Les slugs servent au routage localisé ; ils ne remplacent pas les IDs dans les
jointures. Les alias `alter_target` / `alter_self` décrivent deux formes d’une
même identité et doivent être réciproques.

## Faits

Une famille nucléaire relie un ensemble de parents à un ensemble d’enfants.
Elle implique des arêtes de parenté, mais aussi une fratrie entre enfants et une
relation de consorts entre parents. Les unions et fratries sans descendance
commune documentée sont déclarées séparément.

Chaque fait transporte sa provenance. La transformation duplique cette
provenance sur les arêtes dérivées : elle duplique une preuve de lecture, pas le
fait canonique d’écriture.

## Participants

Un participant est :

- `{entity: id}` pour une identité individuelle ;
- `{group: {id, members}}` pour un collectif, avec membres explicites
  optionnels ;
- `{one_of: [...]}` pour une alternative entre plusieurs candidats.

La projection étendue conserve les groupes comme nœuds. La projection de
compatibilité expose aussi les relations entre membres connus, ce qui permet
aux anciennes vues centrées sur les entités de continuer à fonctionner.

## Arêtes

- `parent` est orientée du parent vers l’enfant ;
- `sibling` et `consort` sont non orientées et utilisent une paire canonique ;
- `consensus` vaut `true`, `false` ou `null` ;
- `source_texts` conserve la citation et les marqueurs d’incertitude.

Ce modèle ne prétend pas établir une vérité mythologique unique. Il rend les
versions comparables, traçables et navigables.
