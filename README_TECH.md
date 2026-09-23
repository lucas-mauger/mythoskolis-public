# Architecture technique de la vitrine publique

## Arborescence

```text
.
├── README.md                         # landing page
├── README_DATA.md                    # modèle, sémantique, qualité
├── README_TECH.md                    # architecture, commandes, CI
├── examples/data/                    # YAML synthétique
├── examples/source-texts/            # deux récits fictifs citables par offsets
├── inspector/                        # interface locale limitée au jeu fictif
├── artifacts/                        # read model JSON généré
├── src/mythoskolis_pipeline/         # référence Python, hors production
├── scripts/                          # validation, génération, métriques, serveur local
├── tests/                            # 29 tests unitaires
└── docs/                             # contrat, audit, périmètre, storyboard
```

## Exécution locale

Python 3.10+ suffit ; la seule dépendance externe est PyYAML.

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 scripts/validate_graph.py
python3 scripts/audit_metrics.py
python3 scripts/generate_graph.py
```

Pour exécuter l’Inspector autonome depuis ce seul dépôt :

```bash
python3 scripts/run_inspector.py
```

Ouvrir `http://127.0.0.1:4578`. La copie éditable est créée sous `.local-demo/`
(ignoré par Git), avec historique et JSON projeté. Voir
[README_INSPECTOR.md](README_INSPECTOR.md).

Pour vérifier que l’artefact versionné est reproductible :

```bash
python3 scripts/generate_graph.py --output /tmp/demo-genealogy.graph.json
diff -u artifacts/demo-genealogy.graph.json /tmp/demo-genealogy.graph.json
```

Chaque CLI accepte `--input`. `generate_graph.py` accepte aussi `--output` et
refuse par défaut de générer si la validation échoue.

## Carte du code

- [`transform.py`](src/mythoskolis_pipeline/transform.py) normalise les nœuds,
  interprète les participants, infère les relations, propage les citations et
  déduplique les deux read models.
- [`validation.py`](src/mythoskolis_pipeline/validation.py) expose 16 règles
  nommées et un rapport avec erreurs, avertissements et métriques.
- [`io.py`](src/mythoskolis_pipeline/io.py) limite les effets de bord à la
  lecture YAML et à l’écriture JSON.
- [`audit_metrics.py`](scripts/audit_metrics.py) rend les chiffres de l’exemple
  reproductibles sans analyser le code source.
- [`run_inspector.py`](scripts/run_inspector.py) expose uniquement l’interface
  locale et les deux récits fictifs ; l’éditeur est sous `inspector/`.

## CI

Le workflow préparé vérifie les poussées sur `vitrine`, `test` et
`feature/**`, ainsi que les PR vers `vitrine`. Il installe la
dépendance, lance les 29 tests, valide l’exemple, imprime ses métriques, génère
un artefact temporaire et le compare au JSON versionné.

Le badge ne sera ajouté qu’après un run distant réussi. Les anciennes Actions
en échec ne permettent pas de conclure sur ce nouveau workflow tant qu’il n’a
pas été poussé.

## Rapport avec la production

La production utilise Astro 5, Tailwind CSS 4, TypeScript/JavaScript, js-yaml
et Vitest. La génération est branchée sur `predev` et `prebuild` et produit des
JSON statiques consommés par l’application. Le dépôt public ne contient pas ce
code : son rôle est de rendre le contrat et les transformations examinables,
avec un Inspector autonome ciblé, sans publier le site, le corpus ou le
HoloGraph.

Voir la [matrice entre affirmations et preuves](docs/audit-comparatif.md#matrice-affirmation--preuve).
