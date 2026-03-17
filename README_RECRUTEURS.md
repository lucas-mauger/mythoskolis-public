# Mythoskolis pour recruteurs

## Ce dépôt montre quoi, concrètement ?

Mythoskolis est un projet de knowledge graph appliqué aux généalogies mythologiques. Le sujet est culturel, mais le travail démontré ici est avant tout data :

- modéliser un domaine non canonique et parfois contradictoire
- transformer une source YAML en graphe JSON exploitable
- conserver la provenance des affirmations
- mettre en place des contrôles qualité autour du pipeline

Le dépôt public a été volontairement réduit pour rendre cette partie lisible en quelques minutes.

## Le problème technique

La généalogie mythologique ressemble à un problème data classique :

- plusieurs sources peuvent décrire la même relation
- certaines filiations sont incertaines ou disputées
- une même entité peut exister sous plusieurs formes ou plusieurs noms
- il faut garder un identifiant stable sans perdre le contexte

Le projet ne "nettoie" pas cette ambiguïté de force. Il la modélise.

## Ce qui sert de preuve dans ce dépôt

| Compétence | Preuve directe |
| --- | --- |
| Data modeling | [docs/domain-model.md](docs/domain-model.md) et [docs/yaml-contract.md](docs/yaml-contract.md) |
| Transformation de données | [src/mythoskolis_pipeline/transform.py](src/mythoskolis_pipeline/transform.py) |
| Validation / QA | [src/mythoskolis_pipeline/validation.py](src/mythoskolis_pipeline/validation.py) |
| Industrialisation simple | [scripts/generate_graph.py](scripts/generate_graph.py), [scripts/validate_graph.py](scripts/validate_graph.py), [scripts/factorize_yaml.py](scripts/factorize_yaml.py) |
| Rigueur de livraison | [tests/](tests/) et [.github/workflows/ci.yml](.github/workflows/ci.yml) |

## Audit du projet privé : ce qui a été retenu

Le projet privé contient bien davantage que ce dépôt public : site Astro complet, corpus éditorial, assets, modules propriétaires.

L'audit en lecture seule a isolé ce qui est le plus démonstratif pour un lecteur data :

- la structure YAML du knowledge graph
- la normalisation des entités et des slugs
- la génération des arêtes de graphe à partir de relations `parents`, `children`, `siblings`, `consorts`
- la gestion du consensus `true` / `false` / `null`
- la prise en charge d'incertitudes (`uncertain_target`, `uncertain_self`)
- la gestion d'alias ou variantes (`alter_self`, `alter_target`)
- les contrôles de couverture et d'intégrité

## Pourquoi c'est pertinent en contexte professionnel

Ce dépôt parle de mythologie, mais sa logique est directement transférable à des cas métier très classiques :

- un référentiel ou un MDM avec variantes
- un pipeline de transformation sur données semi-structurées
- une couche de service préparant un read model pour une application
- des contrôles qualité sur l'intégrité et la couverture des données

## Ce qui est exclu volontairement

- la base de connaissances complète
- le front-end Astro
- les assets du site
- le code propriétaire du graphe interactif
- le contenu éditorial intégral

Le dépôt public n'est donc pas une copie du projet. C'est une vitrine technique concentrée sur les mécanismes de données.

## Parcours conseillé

1. Lire [README_DATA.md](README_DATA.md) pour comprendre le modèle.
2. Parcourir [src/mythoskolis_pipeline/transform.py](src/mythoskolis_pipeline/transform.py) et [src/mythoskolis_pipeline/validation.py](src/mythoskolis_pipeline/validation.py).
3. Ouvrir [README_TECH.md](README_TECH.md) pour voir l'organisation du dépôt et les commandes.
