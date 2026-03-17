# Périmètre public

## Ce qu'est ce dépôt

Une vitrine compacte et relisible des mécanismes de data modeling et de transformation de Mythoskolis.

## Ce qui a été retiré volontairement

- le front-end Astro
- le corpus éditorial complet
- les médias et assets du site
- le code propriétaire de rendu du graphe
- la logique de build spécifique au site

## Pourquoi cette coupe était nécessaire

Le projet privé est plus large et résout plusieurs problèmes à la fois : publication de contenu, UX, médias, routage et exploration du graphe.

Pour un portfolio technique public, cette largeur nuit à la lisibilité. Le dépôt public se concentre donc sur les couches qui démontrent le mieux :

- la conception du knowledge graph
- la modélisation YAML structurée
- la logique de transformation
- la validation et la QA

## Relation avec le dépôt privé

- dépôt privé : source de production, utilisée ici uniquement comme référence de lecture
- dépôt public : vitrine technique distillée

Le dépôt public est informé par le dépôt privé, mais ce n'est pas un clone assaini.
