# Inspector YAML public — démonstration locale

Cette interface est une version autonome et limitée de l’Inspector : elle
permet de manipuler **uniquement le corpus synthétique livré dans ce dépôt**.
Elle n’est pas l’outil de production et ne dépend ni du dépôt privé, ni du site
en ligne, ni d’un compte externe.

## Lancer après un simple clonage

Python 3.10+ et PyYAML suffisent :

```bash
python3 -m pip install -r requirements.txt
python3 scripts/run_inspector.py
```

Ouvrir `http://127.0.0.1:4578`. Si le port est occupé :

```bash
python3 scripts/run_inspector.py --port 4589
```

Le serveur écoute seulement `127.0.0.1` ; il n’est pas exposé au réseau.
Arrêter avec `Ctrl+C` dans le terminal.

## Où vont les modifications ?

Au premier lancement, l’outil copie
[`demo-genealogy-start.yaml`](examples/data/demo-genealogy-start.yaml) vers
`.local-demo/demo-genealogy.yaml`. Les sauvegardes, l’historique et le graphe
projeté restent sous `.local-demo/`, ignoré par Git. Les exemples versionnés et
les [deux récits fictifs](examples/source-texts/README.md) ne sont jamais
modifiés par l’interface.

Le bouton **Revenir au départ** restaure la copie locale initiale et conserve
l’état précédent dans **Annuler**. Au lancement suivant, votre copie locale est
rouverte ; elle n’est pas écrasée automatiquement.

## Parcours conseillé

1. Rechercher **Aube** : une seule tradition parentale est présente au départ.
2. Créer une **famille nucléaire** : parent certain `Terre`, parent
   `one_of(Ciel, Éther)`, enfant `Aube`.
3. Renseigner une source fictive et décocher **Source retenue** pour en faire
   une attestation alternative.
4. Pour une citation précise, ouvrir **Assistant texte source**, charger
   Maélis ou Sorell, sélectionner un extrait et cliquer **Appliquer**. Les
   offsets sont calculés sur la sélection, avec une fin inclusive.
5. **Enregistrer** : le serveur vérifie le document avant d’écrire la copie
   YAML et le JSON projeté.
6. **Check YAML** montre les métriques et le rapport de contrôle. La nouvelle
   carte apparaît dans la vue projetée d’Aube, sans écraser la première.
7. **Annuler** et **Rétablir** permettent de comparer les deux états.

L’interface permet également d’ajouter ou d’éditer des unions et des fratries,
ainsi que de retirer une déclaration ; la suppression reste récupérable par
**Annuler**.

## Limites volontaires

Cette version n’inclut pas la gestion du corpus éditorial, les textes anciens,
le HoloGraph, les médias, les éditeurs de fiches ni les autres écrans internes.
Elle utilise la [projection Python publique](src/mythoskolis_pipeline/transform.py)
et ses validations, pas le pipeline JavaScript de production. La présentation
est proche du principe de la vraie « vue projetée par nœud », mais ce n’est
pas une copie pixel à pixel de l’outil privé.

Le dépôt reste sous [licence propriétaire](LICENSE) : l’exécution locale pour
évaluation est prévue, sans autorisation générale de réutilisation ou de
redistribution.
