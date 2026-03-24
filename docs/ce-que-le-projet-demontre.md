# Ce que ce projet démontre

Mythoskolis est à la fois un projet de médiation culturelle et un terrain
d’expérimentation pour la structuration et l’exploitation de données complexes.

Au-delà du site lui-même, le projet met en évidence plusieurs compétences
directement applicables aux métiers de la data.

---

## Data modeling

Conception d’un modèle de données permettant de représenter un graphe
relationnel complexe.

Le modèle prend en charge :

- des relations familiales multiples (parents, fratries, consorts, enfants) ;
- des variantes selon les traditions et les sources ;
- des relations incertaines ou non consensuelles ;
- des identités alternatives (alter ego) ;
- la traçabilité documentaire des attestations.

La structure a été conçue pour rester **éditable par un humain**
tout en étant **suffisamment formelle pour être validée et transformée automatiquement**.

---

## Knowledge graph design

Le projet repose sur une approche de **knowledge graph** appliquée à un corpus
mythologique.

Les entités (dieux, héros, figures mythiques) sont modélisées comme des nœuds,
reliés par différents types de relations documentées par les sources.

Le modèle permet notamment :

- de naviguer dans le graphe de manière locale (voisinage d’une entité) ;
- d’exposer les variantes de tradition sans les fusionner artificiellement ;
- de conserver un lien explicite entre relation et source antique.

---

## Data transformation pipelines

Les données éditoriales sont maintenues dans un format **YAML structuré**,
pensé pour la lisibilité humaine et l’édition.

Un pipeline de transformation convertit ces données en structures **JSON
optimisées pour la consommation applicative**.

Cette séparation permet :

- de dissocier la **source canonique des données** de leur forme d’exécution ;
- d’optimiser les structures pour l’interface sans sacrifier la lisibilité
  du modèle d’origine.

---

## Data quality et validation

Le projet intègre plusieurs mécanismes de contrôle de cohérence :

- validation structurelle du YAML ;
- vérification des invariants relationnels (symétries, cohérence des relations) ;
- contrôles sur la documentation des sources ;
- vérifications de complétude pour les contenus multilingues.

Ces validations permettent de détecter les incohérences **en amont du build**,
avant toute génération des données finales.

---

## Internal data tooling

Un inspecteur interne a été développé pour faciliter l’édition et la
maintenance du modèle de données.

Cet outil permet notamment :

- d’éditer les entités et leurs relations ;
- de documenter les sources ;
- de manipuler les variantes relationnelles ;
- de visualiser les impacts structurels des modifications.

L’objectif est de **réduire la manipulation directe des fichiers** et de
sécuriser la production des données.

---

## Data governance et provenance

Chaque relation peut être documentée par des sources antiques
(auteur, œuvre, passage).

Le projet maintient donc un lien explicite entre :

- la donnée modélisée ;
- l’attestation textuelle qui la justifie.

Ce principe rapproche le projet de problématiques de **data lineage
et de traçabilité documentaire**.

---

## Documentation technique

Le dépôt public expose volontairement :

- le modèle de données ;
- le contrat YAML ;
- les règles de transformation ;
- les mécanismes de validation et de qualité.

Cette documentation vise à rendre lisible la logique interne du projet
et à montrer la manière dont les données sont structurées,
contrôlées et exploitées.
