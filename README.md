# Mythoskolis - des sources contradictoires à un graphe traçable

Mythoskolis organise des informations généalogiques issues de sources parfois
contradictoires et permet de les modifier sans casser la cohérence du système.
Le site culturel rend ces récits et leurs relations explorables dans le HoloGraph.

Je me reconvertis vers le **support applicatif et fonctionnel / les logiciels métier**,
avec un socle informatique et dix années d’expérience dans l’enseignement.

Le problème résolu est concret : garder une donnée éditable par un humain sans
aplatir ses variantes, puis produire automatiquement un read model fiable pour
la recherche, les fiches et la navigation dans le HoloGraph.

**[Essayer la démo interactive](https://demo-yaml.mythoskolis.com)** ·
**[Voir le site](https://mythoskolis.com)** ·
**[Voir le CV](https://cv.mythoskolis.com)** ·
[Inspector Python local](README_INSPECTOR.md) ·
[LinkedIn](https://www.linkedin.com/in/lucas-mauger/) ·
[Preuves data](README_DATA.md) ·
[Audit et matrice de preuves](docs/audit-comparatif.md)

<p align="center">
  <a href="https://mythoskolis.com/fr/holograph/zeus/">
    <img src="docs/assets/holograph-read-model.webp" width="420" alt="HoloGraph Mythoskolis en mode avancé, avec parents, fratrie, consorts, enfants et indicateurs de variantes" />
  </a>
</p>

<p align="center"><em>Capture d’une démonstration réelle du HoloGraph ; aucun code ni corpus privé n’est inclus dans ce dépôt.</em></p>

## Le système en quelques chiffres

Source et arêtes recomptées au **24 septembre 2026**, sur le commit privé
`bf4821d`. Tests exécutés à cette même date ; gardes relevées lors de l’audit du 7 septembre :

| Mesure | Valeur | Définition |
| --- | ---: | --- |
| Entités stables | 324 | nœuds `entities` de la source canonique |
| Groupes narratifs | 21 | collectifs nommés utilisables comme nœuds |
| Déclarations factorisées | 115 | 107 familles, 7 unions autonomes, 1 fratrie |
| Arêtes entité↔entité | 4 086 | projection dédupliquée pour les vues historiques |
| Arêtes du read model étendu | 4 421 | entités et groupes narratifs après expansion et déduplication |
| Citations attachées | 129 | références attachées aux 115 déclarations |
| Citations uniques | 121 | triplets auteur / œuvre / passage distincts, sans compter les occurrences textuelles |
| Tests automatisés | 137 | cas Vitest exécutés dans le dépôt de production (12 fichiers) |
| Gardes avant écriture | 21 | échecs explicites du chemin de validation de l’Inspector |

La [méthode de comptage et les commandes](docs/audit-comparatif.md#metriques-verifiees)
sont documentées : les anciens chiffres de la vitrine n’ont pas été repris.

## Problème, réponse, preuve professionnelle

| Problème rencontré | Réponse construite | Compétence démontrée |
| --- | --- | --- |
| Traditions divergentes | Consensus tri-état et alternatives `one_of` conservées | Data modeling |
| Noms, langues et identités variables | IDs stables, slugs localisés et alias directionnels réciproques | Référentiels / qualité |
| Source lisible mais coûteuse à servir telle quelle | Déclarations factorisées projetées vers deux read models JSON | Data transformation |
| Risque de liens cassés | Validation avant écriture, tests et génération au build | Data quality |
| Nécessité de justifier un lien | Citation attachée au fait, puis propagée sur les arêtes | Lineage / traçabilité |
| Collectifs difficiles à représenter | Groupes narratifs comme nœuds de premier rang et projection vers leurs membres | Modélisation de graphes |
| Édition manuelle risquée | Inspector spécialisé, historique restaurable et aperçu projeté | Internal tooling / maintenabilité |

## Trois situations à essayer ou à examiner

- **Variantes contradictoires** : conserver deux filiations et leur provenance. Le « consensus » est une convention éditoriale et applicative, pas une mesure scientifique automatique.
- **Maintenance cohérente** : modifier une source YAML factorisée, la valider puis produire des JSON utilisés par plusieurs vues, en conservant les consommateurs historiques.
- **Erreur réversible** : dans la démo, une référence inexistante est signalée ; la vue conserve le dernier état valide et la saisie peut être corrigée ou annulée.

HoloGraph et son [bac à sable généalogique](https://mythoskolis.com/fr/bac-a-sable/)
ont fait l’objet d’un [article de *La Revue française de Généalogie*](https://www.rfgenealogie.com/infos/holograph-une-nouvelle-representation-genealogique-dynamique)
le 5 février 2026. Cette présentation éditoriale indépendante concerne le produit
à cette date, sans constituer une mesure d’adoption ou de qualité logicielle.
Le bac à sable permet de créer un arbre familial ; la démo YAML est un outil distinct.

## Ce qui fonctionne réellement en production

```mermaid
flowchart LR
    A[YAML canonique factorisé] --> B[Validation et projection JS]
    B --> C[Read model entités]
    B --> D[Read model étendu avec groupes]
    C --> E[Fiches et ego-graphs]
    D --> F[HoloGraph]
    A --> G[YAML Inspector]
    G -->|contrôle avant écriture| A
```

Le site est généré avec Astro. La projection JavaScript s’exécute avant le
développement et avant le build ; les composants consomment ensuite les JSON
statiques. Le YAML Inspector travaille sur le même schéma canonique et affiche
la projection par nœud avant enregistrement.

Le pipeline Python présent ici n’est **pas** le pipeline de production. C’est
une [implémentation de référence](src/mythoskolis_pipeline/transform.py),
compacte et testable, qui reproduit la sémantique publique du modèle sur un
[jeu entièrement synthétique](examples/data/demo-genealogy.yaml).

La [démo hébergée](https://demo-yaml.mythoskolis.com) est une implémentation
TypeScript sur corpus fictif, distincte de la production JavaScript privée et
de la référence Python ci-dessous ; aucune parité complète n’est revendiquée.

Une [version publique autonome de l’Inspector](README_INSPECTOR.md) utilise
ce même pipeline de référence sur une copie locale du jeu fictif. Elle permet
de créer ou d’éditer des familles, unions et fratries, de citer les deux récits
fictifs par offsets, puis de vérifier et projeter le YAML. Ce démonstrateur
n’inclut ni l’Inspector de production ni le corpus du site.

## Mon rôle et les décisions structurantes

Je porte l’idée, les règles métier, l’organisation des données et les parcours
de Mythoskolis. J’ai piloté sa réalisation avec des agents IA, notamment Codex,
auxquels une part importante du code, certaines propositions d’architecture et
des tests ont été confiés. J’arbitre les comportements et vérifie les résultats
par des essais fonctionnels et visuels.

Trois capacités se lisent dans ce projet : **formaliser des règles**,
**concevoir un outil de maintenance**, **vérifier et expliquer son fonctionnement**.
La provenance de chaque ligne ou décision technique n’est pas reconstituée.

Les décisions les plus structurantes ont été :

- remplacer des relations répétées par des faits top-level factorisés ;
- séparer la source canonique du read model applicatif ;
- représenter l’incertitude au lieu de la supprimer ;
- traiter les groupes narratifs comme des identités stables ;
- garder les citations au niveau du fait et les propager sans perte ;
- préférer un outil d’édition contraint à des modifications YAML risquées ;
- conserver une sortie compatible avec les consommateurs historiques pendant
  l’introduction du modèle étendu.

Le compromis assumé : le modèle d’écriture reste plus riche que le JSON simple
consommé par certaines vues. La projection concentre donc la complexité et
préserve une couche de compatibilité, au prix de tests ciblés sur davantage de
cas limites.

## Examiner les preuves en cinq minutes

```bash
python3 -m pip install -r requirements.txt
python3 scripts/validate_graph.py
python3 scripts/generate_graph.py
python3 scripts/audit_metrics.py
python3 -m unittest discover -s tests -v
```

Pour manipuler le corpus fictif dans le navigateur après un simple clonage :

```bash
python3 scripts/run_inspector.py
```

Ouvrir `http://127.0.0.1:4578`. L’outil ne se lie qu’à l’interface locale de
l’ordinateur et modifie `.local-demo/demo-genealogy.yaml`, jamais l’exemple
versionné. Voir le [guide de lancement](README_INSPECTOR.md).

Ces commandes valident 16 règles publiques, génèrent
[`artifacts/demo-genealogy.graph.json`](artifacts/demo-genealogy.graph.json) et
exécutent 29 tests sur les groupes, l’incertitude, les contradictions, les
alias, la provenance et l’intégrité référentielle.

Pour approfondir :

- [modèle, sémantique et qualité](README_DATA.md) ;
- [architecture du dépôt, commandes et CI](README_TECH.md) ;
- [contrat YAML](docs/yaml-contract.md) ;
- [pipeline et règles de qualité](docs/pipeline-and-quality.md) ;
- [audit comparatif et preuves](docs/audit-comparatif.md) ;
- [périmètre public / privé](docs/public-scope.md).

## Périmètre de publication

Sont publiés : un contrat documenté, une réimplémentation Python de référence,
un exemple fictif, deux textes sources originaux, une interface d’édition
locale limitée à ce corpus, son artefact JSON, des tests et des résultats
d’audit agrégés. Restent privés : le corpus complet, le front Astro, les médias,
le code de rendu du HoloGraph et l’Inspector interne de production.

Cette absence est une limite de publication, pas une affirmation d’open source.
Le dépôt est distribué sans licence d’utilisation ; voir [LICENSE](LICENSE).

## English summary

Mythoskolis turns conflicting and uncertain mythological sources into a
traceable knowledge graph used by a live web application. The private
production system keeps a human-editable factorized YAML source, validates it,
and projects it into application read models. This public repository contains
synthetic data, two fictional source texts, a runnable local Inspector
demonstration, a tested Python reference implementation and an evidence-based
architecture review.
