# Démonstration du YAML Inspector — corpus fictif

> Archive : scénario de capture conçu avant la démo live, conservé comme document de tournage ; aucune vidéo publiée n’est annoncée. Pour essayer l’outil : [démo interactive](https://demo-yaml.mythoskolis.com).

Ce document concerne la **capture de l’Inspector privé**. Une
[version autonome et exécutable depuis le seul dépôt public](../README_INSPECTOR.md)
est disponible séparément ; elle expose les mêmes notions publiables avec une
interface ciblée. La capture utilise uniquement un jeu de
départ fictif et les [deux textes sources fictifs](../examples/source-texts/README.md)
du dépôt public. Aucun écran de maintenance du corpus réel n’est montré.

## Préparer une copie temporaire

Depuis `/home/lucas/dev/mythoskolis`, copier l’état initial **sans** famille
alternative, puis lancer le serveur autonome avec tous les chemins de la démo
redirigés :

```bash
cp ../mythoskolis-public/examples/data/demo-genealogy-start.yaml /tmp/mythoskolis-inspector-demo.yaml
env \
  FACTORIZED_DOCUMENT_PATH=/tmp/mythoskolis-inspector-demo.yaml \
  FACTORIZED_PROJECTED_PATH=/tmp/mythoskolis-inspector-projected.json \
  FACTORIZED_HISTORY_PATH=/tmp/mythoskolis-inspector-history.json \
  FACTORIZED_SOURCES_PATH=/tmp/mythoskolis-inspector-sources.yaml \
  FACTORIZED_SOURCE_TEXTS_DIR=/home/lucas/dev/mythoskolis-public/examples/source-texts \
  PORT=4578 \
  node tools/yaml-server-factorized.mjs
```

Ouvrir `http://127.0.0.1:4578`. Le port est modifiable si nécessaire. Le
registre temporaire est vide à la première ouverture ; si un fichier ancien
existe déjà à ce chemin, en vérifier le contenu avant l’enregistrement.

**Avant de filmer**, ouvrir aussi `http://127.0.0.1:4578/md/source-texts` dans
un autre onglet : la réponse doit contenir **exactement deux** IDs,
`maelis-origines-du-monde` et `sorell-origines-du-monde`. Si elle affiche
Hésiode ou d’autres auteurs réels, le navigateur pointe sur une ancienne
instance ou sur `tools/yaml-server-new.mjs` ; ne pas enregistrer. Vérifier les
deux lignes « Textes sources » et « Registre bibliographique » affichées dans
le terminal au démarrage. Le script à lancer est bien
`tools/yaml-server-factorized.mjs`, pas `npm run yaml:tool`.

Un autre serveur peut déjà occuper `4567` ou `4578`. Dans ce cas, choisir un
port libre, par exemple `4589`, à la fois dans la commande et dans les deux
URLs du navigateur. Ne pas réutiliser un onglet resté sur l’ancien port.

## Scénario principal — environ 70 secondes

1. Rechercher **Aube** et montrer une seule tradition parentale retenue :
   `Ciel + Terre`, citation `D-001`.
2. Créer une **nouvelle famille nucléaire** dans l’Inspector.
3. Saisir `Terre` comme parent certain, puis `one_of(Ciel, Éther)` comme parent
   incertain ; sélectionner `Aube` comme enfant.
4. Documenter cette seconde tradition avec une source entièrement fictive :
   auteur `Corpus alternatif`, œuvre `Registre B`, passage `D-002`, statut
   alternatif / non consensuel.
5. Enregistrer et montrer le contrôle avant écriture. Ouvrir **Check YAML** et
   montrer son résultat positif.
6. Revenir à la vue projetée d’Aube : la nouvelle carte jaune porte
   `1 incertain`, les deux candidats et la citation, sans effacer la carte
   retenue.
7. Montrer **Annuler**, puis **Rétablir** : la carte alternative disparaît et
   réapparaît.

Le script oral et la feuille de tournage sont conservés dans `overlay/`, hors
du dépôt public, tant que la vidéo n’est pas finalisée.

## Variante courte : citation par offsets

Pour montrer en plus l’assistant de textes sources, utiliser l’un des deux
récits fictifs proposés par le catalogue. Charger le texte dans **Assistant
texte source**, sélectionner une phrase, puis cliquer **Appliquer**. Le champ
de passage reçoit alors une référence locale du type
`maelis-origines-du-monde-[1160:1208]`. Les bornes sont inclusives et dérivées
de la sélection réelle, non inventées au montage. Cette étape peut faire
l’objet d’une seconde courte vidéo si elle rallonge trop le scénario principal.

## Contrôles de publication

- Ne montrer ni données ni listes de sources du corpus privé.
- Capturer uniquement la fenêtre du navigateur ; éviter terminal, chemins
  locaux et fichiers YAML/JSON bruts.
- Vérifier que les seules entités visibles sont fictives.
- Exporter une vidéo lisible en 1280×720 ou davantage, idéalement sous 10 Mo.
- Ajouter ensuite le clip et son lien dans le README public.
