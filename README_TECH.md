# Mythoskolis technique

## Objectif de ce dépôt public

Le projet privé Mythoskolis contient un site complet. Cette version publique ne garde qu'une tranche compacte et relisible du système :

- le contrat d'entrée pour le YAML généalogique
- le code de transformation qui produit le graphe JSON
- le code de validation qui contrôle l'intégrité et la couverture
- les tests et la CI

## Arborescence

```text
.
├── README.md
├── README_RECRUTEURS.md
├── README_DATA.md
├── README_TECH.md
├── docs/
│   ├── domain-model.md
│   ├── pipeline-and-quality.md
│   ├── public-scope.md
│   └── yaml-contract.md
├── examples/data/
│   ├── README.md
│   └── demo-genealogy.yaml
├── artifacts/
│   └── demo-genealogy.graph.json
├── scripts/
│   ├── factorize_yaml.py
│   ├── generate_graph.py
│   └── validate_graph.py
├── src/mythoskolis_pipeline/
│   ├── __init__.py
│   ├── io.py
│   ├── transform.py
│   └── validation.py
└── tests/
```

## Carte du code

### `src/mythoskolis_pipeline/transform.py`

Cœur de la transformation :

- normalisation des entités
- extraction des slugs localisés
- expansion des relations groupées et incertaines
- nettoyage et déduplication des sources
- déduplication des relations avec consensus tri-état
- helpers de factorisation du YAML

### `src/mythoskolis_pipeline/validation.py`

Règles de qualité :

- identifiants d'entités dupliqués
- cibles de relation orphelines
- sections de relation inconnues
- sources manquantes ou inutilisables
- alias cassés
- couverture du graphe après transformation

### `scripts/*.py`

Points d'entrée CLI très fins :

- `generate_graph.py` génère le JSON
- `validate_graph.py` produit un rapport de contrôle
- `factorize_yaml.py` regroupe les blocs de relation répétitifs

## Commandes

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_graph.py
python3 scripts/generate_graph.py
python3 scripts/factorize_yaml.py --input examples/data/demo-genealogy.yaml --output artifacts/demo-genealogy.factorized.yaml
python3 -m unittest discover -s tests -v
```

Chaque script accepte aussi `--input`, et `generate_graph.py` accepte `--output`.

## Pourquoi Python ici ?

Le dépôt privé de production utilise une autre couche d'exécution pour le site. La vitrine publique réimplémente volontairement le pipeline data sous une forme Python compacte parce que :

- le dépôt reste plus petit
- la logique de transformation se lit sans bruit framework
- la vérification locale reste simple avec peu de dépendances

## CI

La CI est volontairement minimale :

- installation de `PyYAML`
- exécution des tests unitaires
- validation du dataset de démonstration
- génération de l'artefact JSON de démonstration

Le workflow est défini dans [.github/workflows/ci.yml](.github/workflows/ci.yml).
