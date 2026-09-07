# Jeu de démonstration

`demo-genealogy.yaml` est un corpus entièrement synthétique. Il sert à montrer
le contrat public sans recopier la base, les textes ou les sources du projet
privé.

Il couvre volontairement :

- une famille nucléaire factorisée ;
- un groupe narratif et ses membres ;
- une parenté alternative avec `one_of` ;
- deux déclarations contradictoires qui produisent un consensus `null` ;
- une relation autonome de consorts et une fratrie partielle ;
- une paire d’alias directionnels réciproques ;
- une provenance synthétique attachée à chaque déclaration.

Pour valider puis projeter l’exemple :

```bash
python3 scripts/validate_graph.py
python3 scripts/generate_graph.py
```
