# Textes sources fictifs pour la démonstration

Ces deux récits sont des créations originales, entièrement fictives et en
français. Ils ne reprennent aucun passage du corpus éditorial de production.

| Texte | Auteur fictif | Époque fictive | Version des filiations |
| --- | --- | --- | --- |
| [Le Chant des premières lisières](maelis-origines-du-monde.md) | Maélis des Brumes | Âge des Sillons | Terre précède Ciel ; Ciel et Terre donnent Aube, Orage et Éclair ; Éther donne Vent. |
| [Le Livre des eaux renversées](sorell-origines-du-monde.md) | Sorell des Hautes Eaux | Âge des Marées d’encre | Mer donne Terre ; Terre et Éther donnent Aube ; Nuit et Vent donnent Orage et Éclair ; Mer donne Vent. |

Les deux versions mettent en scène **Ciel, Terre, Éther, Aube/Aurore, Orage,
Éclair et Vent**, ainsi que le groupe narratif **Fronts orageux**. Elles
introduisent aussi **Nuit** et **Mer** : ces deux noms sont présents dans les
textes, mais ne sont pas encore des entités du YAML synthétique. Ne pas les
sélectionner comme participants d’une relation tant qu’ils n’ont pas été créés
dans ce YAML.

Pour essayer immédiatement l’Assistant texte source depuis ce seul dépôt,
suivre le [guide de l’Inspector public](../../README_INSPECTOR.md). Pour filmer
la véritable interface privée sur le même corpus fictif, lancer son serveur
autonome avec
le jeu YAML fictif, un registre bibliographique temporaire et **ce répertoire**
comme catalogue :

```bash
cd /home/lucas/dev/mythoskolis
env \
  FACTORIZED_DOCUMENT_PATH=/tmp/mythoskolis-inspector-demo.yaml \
  FACTORIZED_PROJECTED_PATH=/tmp/mythoskolis-inspector-projected.json \
  FACTORIZED_HISTORY_PATH=/tmp/mythoskolis-inspector-history.json \
  FACTORIZED_SOURCES_PATH=/tmp/mythoskolis-inspector-sources.yaml \
  FACTORIZED_SOURCE_TEXTS_DIR=/home/lucas/dev/mythoskolis-public/examples/source-texts \
  PORT=4578 \
  node tools/yaml-server-factorized.mjs
```

Le port `4578` évite un éventuel serveur déjà lancé sur `4567`. La copie
temporaire du YAML doit être préparée avant cette commande. L’Inspector charge
alors seulement les deux textes ci-dessus pour l’assistant de passages. Une
vérification rapide est d’ouvrir `/md/source-texts` sur **le même port** et de
contrôler que le catalogue contient uniquement les IDs Maélis et Sorell. Si
des auteurs réels apparaissent, arrêter cette capture et relancer le serveur
autonome avec les variables ci-dessus. Une
sélection produit une référence à bornes inclusives, par exemple
`maelis-origines-du-monde-[1160:1208]` pour la phrase « Ciel et Terre
engendrèrent encore Orage et Éclair ». L’offset dépend du texte exact servi :
si le récit est modifié, il faut sélectionner à nouveau le passage.
