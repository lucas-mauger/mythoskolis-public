# Mythoskolis pour profils data

## Problème modélisé

Mythoskolis traite un domaine où la relation "parent de", "frère de" ou "consort de" n'est pas toujours unique ni consensuelle.

Les exigences de modélisation sont donc les suivantes :

- une entité doit garder un identifiant stable
- une relation doit garder sa provenance
- plusieurs déclarations peuvent décrire la même arête
- l'incertitude ne doit pas être perdue pendant la transformation
- le graphe de sortie doit être directement consommable par un visualiseur ou une API

## Modèle d'entrée

La source de vérité est un YAML unique contenant une liste `entities`.

Chaque entité peut définir :

- `id` : clé stable
- `slug` : slug principal ou structure localisée
- `name` : nom simple ou localisé
- `alter_self` / `alter_target` : alias ou variante orientée
- `relations` : blocs `parents`, `children`, `siblings`, `consorts`

Chaque entrée de relation peut contenir :

- `id` ou `ids`
- `consensus`
- `sources[]`
- `uncertain`
- `uncertain_target`
- `uncertain_self`
- le format historique `one_of`, encore supporté comme alias de `uncertain`

Le contrat complet est documenté dans [docs/yaml-contract.md](docs/yaml-contract.md).

## Sémantique importante

### 1. Consensus tri-état

Le graphe de sortie ne se limite pas à `true` ou `false`.

- `true` : toutes les déclarations convergent
- `false` : toutes les déclarations sont non consensuelles
- `null` : certaines déclarations sont consensuelles et d'autres non

Cette consolidation est gérée dans [src/mythoskolis_pipeline/transform.py](src/mythoskolis_pipeline/transform.py).

### 2. Relations groupées

Une ligne YAML peut porter plusieurs cibles via `ids`.
Le pipeline l'expanse en plusieurs arêtes tout en préservant le contexte de groupe.

Exemple : un même passage source peut déclarer plusieurs enfants ou plusieurs frères.

### 3. Incertitude sur la cible ou sur l'entité source

- `uncertain` signifie qu'une incertitude porte sur les deux côtés de la relation et doit être documentée de manière symétrique
- `uncertain_target` signifie qu'une ou plusieurs cibles alternatives sont possibles
- `uncertain_self` signifie qu'une autre entité pourrait être la véritable entité source

Cela permet d'exprimer des cas plus fins qu'un simple booléen "incertain".

### 4. Alias orientés

`alter_self` et `alter_target` permettent de relier deux formes d'une même entité selon le sens de lecture du graphe. C'est utile pour les variantes de noms ou les formes narratives secondaires.

## Pipeline

```text
YAML d'entrée
  -> validation de structure et d'intégrité
  -> normalisation des entités
  -> expansion des relations groupées et incertaines
  -> déduplication des arêtes et des sources
  -> calcul du consensus final
  -> export JSON
```

Les scripts exposés publiquement sont :

- `python3 scripts/validate_graph.py`
- `python3 scripts/generate_graph.py`
- `python3 scripts/factorize_yaml.py`

## Contrôles qualité

Le dépôt public garde les contrôles les plus parlants du projet privé :

- identifiants d'entités dupliqués
- cibles de relation orphelines
- alias pointant vers une entité inexistante
- relations sans sources exploitables
- sections de relation non reconnues
- couverture du graphe après transformation

La logique est décrite dans [docs/pipeline-and-quality.md](docs/pipeline-and-quality.md).

## Pourquoi ce dépôt parle à un recruteur data

Le sujet n'est pas un cas BI classique, mais les mécanismes sont directement transposables à :

- un référentiel maître
- un read model pour application
- un pipeline d'analytics engineering
- un contrôle qualité sur données semi-structurées

Ce dépôt montre surtout une capacité à :

- formaliser un domaine ambigu
- transformer une source semi-structurée
- rendre explicites les règles de qualité
- documenter un contrat de données lisible
