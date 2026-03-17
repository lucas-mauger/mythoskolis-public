# Pipeline et contrôles qualité

## Étapes du pipeline

### 1. Chargement

`src/mythoskolis_pipeline/io.py` lit le YAML et écrit les artefacts JSON ou YAML.

### 2. Validation de l'entrée

`src/mythoskolis_pipeline/validation.py` contrôle le dataset avant transformation.

Principaux contrôles :

- identifiants d'entités dupliqués
- sections de relation inconnues
- cibles de relation manquantes
- alias pointant vers des entités absentes
- entrées de relation sans source exploitable

### 3. Transformation

`src/mythoskolis_pipeline/transform.py` réalise le travail structurel :

- normalisation des noms et des slugs
- expansion des cibles groupées
- expansion des cas `uncertain`
- expansion des cas `uncertain_target` et `uncertain_self`
- compatibilité avec l'ancien alias `one_of`
- conversion des déclarations en arêtes de graphe
- déduplication des sources
- déduplication des arêtes
- calcul du consensus final tri-état

### 4. Validation de la couverture en sortie

Le pipeline public garde un contrôle de couverture inspiré du projet privé :

- compter les relations rattachées à chaque entité après expansion
- comparer ce total aux arêtes réellement produites
- signaler immédiatement tout écart

Cela évite qu'un filtrage introduit par erreur fasse disparaître des liens sans bruit.

## Factorisation

`scripts/factorize_yaml.py` regroupe les entrées de relation répétitives en blocs `ids` quand leurs métadonnées sont identiques.

Objectifs :

- réduire la duplication dans le YAML
- rendre visibles les groupes partageant la même source
- garder une source éditable compacte sans changer la sémantique

## Exemple de flux QA

```bash
python3 scripts/validate_graph.py --input examples/data/demo-genealogy.yaml
python3 scripts/generate_graph.py --input examples/data/demo-genealogy.yaml --output artifacts/demo-genealogy.graph.json
```

## Pourquoi ces contrôles comptent

L'enjeu n'est pas seulement de produire du JSON. Il est de garantir que :

- le graphe reste fidèle à la source
- la provenance est conservée
- les déclarations ambiguës restent interrogeables
- la maintenance n'introduit pas de régressions silencieuses
