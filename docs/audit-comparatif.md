# Audit comparatif — production et vitrine publique

Audit réalisé le 7 septembre 2026, en lecture seule sur la source de production
avant modification de la vitrine. Les deux worktrees étaient propres au début
de l’intervention.

## Synthèse courte

La valeur du projet ne réside plus dans un simple flux « relations par entité
YAML → JSON ». Le système actuel sépare 324 identités et 21 groupes narratifs
de 115 faits factorisés ; il les projette vers deux read models, puis les sert
dans une application Astro bilingue et un HoloGraph interactif.

L’ancienne vitrine data était cohérente avec une étape antérieure du projet,
mais son contrat, ses chiffres et son script de factorisation étaient devenus
obsolètes. Elle comptait 10 tests et répétait la même proposition de valeur
dans quatre README. La refonte aligne le contrat public sur les schémas top-level
actuels, porte les tests à 29 et présente le Python comme une référence, jamais
comme le pipeline de production.

## Architecture observée dans le dépôt privé

| Couche | Réalité actuelle | Ce qu’elle démontre |
| --- | --- | --- |
| Application | Astro 5, Tailwind CSS 4, TypeScript/JavaScript, contenu Markdown/YAML | intégration produit et livraison statique |
| Source canonique | `data/genealogie.yaml`, schémas top-level factorisés | modélisation, normalisation, maintenabilité |
| Projection | `genealogie-transforms.mjs` puis générateur JSON sur `predev` / `prebuild` | transformation et read models |
| Qualité | gardes de l’Inspector, schémas Astro, 137 tests Vitest exécutés le 24/09/2026, workflow de build | prévention des régressions |
| Provenance | citations auteur/œuvre/passage, registre bibliographique, textes sourcés | lineage documentaire |
| Maintenance | YAML Inspector, MD Inspector, gestionnaires de médias et contributions | outillage interne ciblé |
| Consommation | fiches, recherche localisée, ego-graphs et HoloGraph | donnée utilisée par un vrai produit |

### Données et navigation

Les IDs sont les clés de jointure entre le graphe et les collections
éditoriales. Les slugs et libellés ont des variantes FR/EN. La recherche du
HoloGraph normalise casse et accents ; la recherche éditoriale classe aussi les
groupes narratifs et utilise des noms localisés. Des tests couvrent les
homonymes et les retours vers l’ID stable lorsque les slugs deviennent ambigus.

### Relations et ambiguïté

Les faits top-level sont des familles nucléaires, unions et fratries. Leurs
participants peuvent être des entités, des groupes ou une alternative
`one_of`. La projection infère les quatre quadrants des ego-graphs, développe
les membres connus, conserve les groupes comme nœuds et déduplique les arêtes.

Le consensus est tri-état après rapprochement des déclarations. L’incertitude
indique le côté concerné et garde la liste des autres candidats. Les citations
sont propagées sur les arêtes sans perdre le fait source.

### HoloGraph et groupes narratifs

Le HoloGraph consomme la vue étendue tout en maintenant une vue entité↔entité
pour les composants historiques. Les groupes peuvent rester repliés comme une
unité nommée ou exposer leurs membres selon le contexte. La même identité de
groupe est désormais partagée entre le graphe, les fiches et la recherche.

### YAML Inspector rationalisé

L’outil actuel ne se présente plus comme une édition libre d’un grand YAML. Il
est organisé autour des identités, familles, unions et fratries. Il offre une
vue projetée par nœud, un contrôle avant sauvegarde, un registre de sources, un
assistant de sélection de passages, l’annulation/rétablissement et un historique
de 50 états. Le [scénario de démonstration](yaml-inspector-demo.md) explique ce
flux comme réduction du risque de maintenance.

## Évolutions significatives

| Date / commit | Évolution | Lecture professionnelle |
| --- | --- | --- |
| nov. 2025 — `5876717`, `797d138` | premiers inspecteurs YAML et Markdown | passage d’éditions manuelles à un outillage de domaine |
| 23 fév. 2026 — `be5eb91` | extraction des transformations partagées et ajout de tests | réduction de dette et logique testable hors UI |
| 9 mars 2026 — `0753ed1` | adoption de la donnée factorisée | source canonique séparée des vues dérivées |
| 2–3 avr. 2026 — `f8d72c4`, `5aa5d02` | schémas top-level, migration, comparaison et Inspector dédié | refonte de modèle guidée par des cas réels |
| 21 avr. 2026 — `25bb991` | simplification du rendu HoloGraph | maîtrise de complexité et comportement mobile |
| 7 sept. 2026 — `a6dd81a` | groupes narratifs unifiés entre graphe et éditorial | alignement de référentiels entre consommateurs |

L’archive `data/legacy/genealogie.legacy.yaml`, le convertisseur de migration et
le comparateur de projection gardent une trace explicite du passage de l’ancien
modèle au modèle factorisé.

## Métriques vérifiées

Actualisation du 24 septembre 2026 : source et arêtes recomptées sur `bf4821d`,
137 tests Vitest exécutés avec succès dans 12 fichiers. Les 93 tests cités dans
le récit initial correspondent à l’audit du 7 septembre. Les relations par nœud,
attachements sur arêtes et gardes ci-dessous restent des relevés du 7 septembre.
Les 29 tests Python publics passent ; l’artefact fictif régénéré est identique.

| Mesure | Valeur | Calcul reproductible dans le privé |
| --- | ---: | --- |
| Entités | 324 | longueur de `entities` dans `data/genealogie.yaml` |
| Groupes narratifs | 21 | longueur de `narrative_groups` |
| Déclarations | 115 | 107 `nuclear_families` + 7 `consorts` + 1 `siblings` |
| Citations attachées | 129 | lignes `sources` des 115 déclarations |
| Citations uniques | 121 | triplets distincts auteur / œuvre / passage |
| Relations projetées par nœud | 1 009 | entrées `parents`, `children`, `siblings`, `consorts` après projection |
| Arêtes entité↔entité | 4 086 | longueur de `relations` dans le JSON généré |
| Arêtes étendues | 4 421 | longueur de `extended_relations` |
| Attachements de citation sur arêtes étendues | 4 554 | somme des `source_texts` |
| Tests exécutés au 24/09/2026 | 137 | `npm test` : 12 fichiers Vitest, tous réussis |
| Gardes Inspector | 21 | sites `throw new Error` du chemin de validation avant écriture |

Commandes de contrôle utilisées depuis la racine privée :

```bash
# Depuis le dépôt privé : source canonique (comptages agrégés uniquement)
node --input-type=module <<'JS'
import fs from 'node:fs';
import yaml from 'js-yaml';
const d = yaml.load(fs.readFileSync('data/genealogie.yaml', 'utf8'));
const facts = [...d.nuclear_families, ...d.consorts, ...d.siblings];
const sources = facts.flatMap(f => f.sources || []);
console.log({ entities: d.entities.length, groups: d.narrative_groups.length,
  families: d.nuclear_families.length, consorts: d.consorts.length,
  siblings: d.siblings.length, declarations: facts.length,
  attachedCitations: sources.length,
  uniqueCitations: new Set(sources.map(s => JSON.stringify([s.author, s.work, s.passage]))).size });
JS

npm run generate:genealogie:new
# Sortie générée, après exécution du hook predev/prebuild
node -e 'const d=require("./public/data/genealogie.json"); console.log(d.entities.length,d.narrative_groups.length,d.relations.length,d.extended_relations.length)'

# Nombre de cas réellement exécutés
npm test

# Gardes du validateur de l’Inspector (helpers + validateFactorizedDocument)
sed -n '314,438p' tools/yaml-server-factorized.mjs | rg -c 'throw new Error'

# Cohérence des groupes entre graphe et collections éditoriales
npm run audit:narrative-groups
```

Le détail des déclarations et citations a été calculé par lecture YAML avec
`js-yaml`; les arêtes ont été lues dans l’artefact régénéré au même commit.

## Matrice affirmation → preuve

| Affirmation publique | Preuve de production privée | Preuve publiable |
| --- | --- | --- |
| La source est factorisée | `data/genealogie.yaml` ; `projectFactorizedGenealogieData` | [contrat](yaml-contract.md), [exemple](../examples/data/demo-genealogy.yaml) |
| La projection produit deux read models | `scripts/generate-genealogie-json-new.mjs` ; `package.json` (`predev`, `prebuild`) | [transformeur](../src/mythoskolis_pipeline/transform.py), [artefact](../artifacts/demo-genealogy.graph.json) |
| Les contradictions restent visibles | `dedupeRelations` et tests de consensus mixte | `test_conflicting_declarations_produce_null_consensus` |
| Les groupes sont des nœuds | `normalizeNarrativeGroup`, `extended_relations`, composants HoloGraph | `test_group_is_a_first_class_extended_node` |
| Les citations suivent les arêtes | `cleanSources`, `dedupeSources`, génération de `source_texts` | exemple D-001…D-004 et artefact JSON |
| Les IDs, slugs et alias sont contrôlés | `validateFactorizedDocument` dans le serveur de l’Inspector | [16 règles publiques](../src/mythoskolis_pipeline/validation.py) |
| L’édition limite les erreurs manuelles | Inspector : check, vue projetée, historique, registre de sources | [capture prévue](yaml-inspector-demo.md) ; [démonstrateur autonome](../README_INSPECTOR.md) |
| La recherche gère localisation et homonymes | `holograph-search.test.ts`, `editorial-search.test.ts`, `genealogie-shared.test.ts` | description vérifiable, sans copier le code |
| Les groupes relient graphe et éditorial | `scripts/audit-narrative-groups.mjs`, commit `a6dd81a` | métrique et décision documentées |
| Les exemples sont exécutables | production JS privée | 29 tests, CLI, CI, comparaison d’artefact et Inspector public local |

## Écarts corrigés dans la vitrine

- 267 / 806 / 1 862 remplacés par les mesures actuelles et définies ;
- contrat par-entité remplacé par les schémas top-level ;
- `one_of` décrit comme alternative de participant, pas comme ancien alias
  générique d’`uncertain` ;
- script public de « factorisation » retiré, puisque la factorisation est
  désormais le format d’entrée ;
- statut de la version Python rendu explicite ;
- exemple, artefact, tests, validation et CI réalignés ;
- contenu recruteur fusionné dans la landing page ;
- date de branche périssable supprimée ;
- workflow étendu à `main` et `public_v2` ;
- absence de licence rendue explicite.

## Limites et recommandations privées

- La CI de production devrait exécuter `npm test` explicitement avant le build.
- Les 21 gardes sont un compte statique de branches d’échec, pas une mesure de
  couverture ; les 137 tests exécutés au 24/09/2026 apportent une preuve comportementale ciblée.
- L’Inspector et la projection refusent certaines incertitudes portant sur des
  groupes : cette limite doit rester visible tant qu’elle n’est pas modélisée.
- Le journal interne est riche mais le README privé et le changelog racine sont
  partiellement en retard sur le pipeline factorisé.
- Le workflow privé appelle actuellement `npm run format -- --check` alors que
  le script `format` contient `prettier --write .` ; une commande CI dédiée
  `prettier --check .` serait plus sûre et plus explicite.
