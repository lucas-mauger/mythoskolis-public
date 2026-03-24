# Mythoskolis public

Bienvenue sur le dépôt public **Mythoskolis**.
Cette branche du dépôt est la dernière en date, datée au 17 mars 2026.
(précédente branche datée au 7 janvier 2026)

---

## Mon profil Linkedin

[![LinkedIn](https://img.shields.io/badge/LinkedIn-lucas--mauger-0A66C2?logo=linkedin&logoColor=white)](https://www.linkedin.com/in/lucas-mauger/)

---

Ce dépôt est une vitrine technique centrée sur la couche data de Mythoskolis.

Il ne cherche pas à reproduire le site public ni le projet privé dans son ensemble. Il isole volontairement ce qui intéresse le plus un recruteur technique ou un profil data : le contrat YAML du knowledge graph, la logique de transformation, les contrôles qualité et la forme du graphe JSON généré.

## Choisir votre entrée

| Profil | Commencer par | Ce que vous y trouverez |
| --- | --- | --- |
| Recruteur / manager | [README_RECRUTEURS.md](README_RECRUTEURS.md) | une lecture rapide orientée compétences, preuves et transférabilité métier |
| Data engineer / analytics engineer | [README_DATA.md](README_DATA.md) | le modèle de données, la sémantique des relations, la logique de pipeline et les règles de qualité |
| Développeur / relecteur technique | [README_TECH.md](README_TECH.md) | l'arborescence, les scripts, les tests, la CI et les points d'extension |

## Ce que ce dépôt démontre

- la modélisation de données généalogiques ambiguës dans une source YAML structurée
- la transformation de déclarations groupées, contradictoires ou incertaines en arêtes de graphe JSON
- la conservation de la provenance via les citations de sources
- la validation de l'intégrité référentielle, des alias d'entités et de la couverture du graphe

## Repères issus de l'audit du dépôt privé

Le dépôt privé a été audité en lecture seule avant cette refonte.

- 267 entités dans la source YAML factorisée
- 806 entrées de relation avant expansion
- 1 862 arêtes après normalisation et déduplication
- cas avancés explicitement gérés : relations groupées, consensus tri-état, cibles incertaines, entités source incertaines, alias via `alter_self` et `alter_target`

Aucune donnée privée, aucun asset du site et aucun corpus éditorial n'ont été recopiés ici. Le dépôt public n'expose que les contrats et les mécanismes.

## Arborescence utile

```text
mythoskolis-public/
├── README.md
├── README_RECRUTEURS.md
├── README_DATA.md
├── README_TECH.md
├── docs/
├── examples/data/
├── artifacts/
├── scripts/
├── src/mythoskolis_pipeline/
└── tests/
```

## Vue rapide du pipeline

```mermaid
flowchart LR
    A[Échantillon YAML public] --> B[validate_graph.py]
    A --> C[factorize_yaml.py]
    A --> D[generate_graph.py]
    D --> E[Artefact JSON]
    B --> F[Rapport de contrôle]
```

## Démarrage rapide

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_graph.py
python3 scripts/generate_graph.py
python3 scripts/factorize_yaml.py --input examples/data/demo-genealogy.yaml --output artifacts/demo-genealogy.factorized.yaml
python3 -m unittest discover -s tests -v
```

Le fichier d'entrée par défaut est `examples/data/demo-genealogy.yaml`. Il pourra être remplacé ensuite par ton propre export YAML public via `--input`.

## Périmètre public

- inclus : contrat de données, code de transformation, contrôles qualité, mini-échantillon synthétique, artefact JSON de démonstration, documentation ciblée
- exclus : base complète, front Astro, assets du site, pages éditoriales, module de graphe propriétaire, logique de build spécifique au site

Le détail de ce cadrage figure dans [docs/public-scope.md](docs/public-scope.md).

## Ce que ce projet démontre (côté data)

Bien que Mythoskolis soit avant tout un projet de médiation culturelle consacré
à la mythologie grecque, le projet sert également de terrain
d'expérimentation pour la structuration et l'exploitation de données complexes.

Le dépôt public expose notamment :

- le modèle de données ;
- le contrat YAML utilisé pour structurer les entités et relations ;
- le pipeline de transformation vers les structures JSON utilisées par le site ;
- les mécanismes de validation et de contrôle de cohérence.

Pour une présentation détaillée des aspects techniques et data du projet :

➡ **Voir : [Ce que le projet démontre](./docs/ce-que-le-projet-demontre.md)**
