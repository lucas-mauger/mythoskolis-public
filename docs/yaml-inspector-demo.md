# Démonstration du YAML Inspector — storyboard

Le YAML Inspector est un outil privé de maintenance. Il n’est pas copié dans ce
dépôt et aucune fausse interface n’a été créée. Ce storyboard décrit une capture
fidèle à réaliser avec le vrai outil et le jeu synthétique public.

## Message à faire passer

Une relation complexe est saisie une fois, documentée à la source, contrôlée
avant écriture puis projetée dans toutes les vues nécessaires. L’outil réduit
les manipulations YAML répétitives et rend une erreur visible avant qu’elle
n’atteigne le build ou le HoloGraph.

## Préparation sûre

Depuis le dépôt privé, travailler sur une copie temporaire du fichier public et
rediriger également projection et historique vers `/tmp`. Ne jamais ouvrir la
base privée pendant l’enregistrement.

```bash
cp ../mythoskolis-public/examples/data/demo-genealogy.yaml /tmp/mythoskolis-inspector-demo.yaml
FACTORIZED_DOCUMENT_PATH=/tmp/mythoskolis-inspector-demo.yaml \
FACTORIZED_PROJECTED_PATH=/tmp/mythoskolis-inspector-projected.json \
FACTORIZED_HISTORY_PATH=/tmp/mythoskolis-inspector-history.json \
PORT=4567 node tools/yaml-server-factorized.mjs
```

Le serveur doit afficher l’interface à `http://127.0.0.1:4567`.

## Scénario de 45 à 60 secondes

1. **Partir de la vue projetée.** Rechercher « Aube » et montrer les quatre
   quadrants. Le spectateur comprend d’abord le résultat, pas le YAML.
2. **Créer une famille nucléaire.** Ajouter `terre` comme parent, `aube` comme
   enfant et un second parent avec `one_of: ciel / ether`.
3. **Documenter le fait.** Dans le même formulaire, choisir une entrée du
   registre de sources ou saisir la citation synthétique `Corpus alternatif —
   Registre B — D-002`, avec consensus non consensuel.
4. **Provoquer un contrôle.** Remplacer brièvement `ether` par un ID inconnu,
   cliquer « Check YAML » et cadrer l’erreur de référence. Corriger l’ID.
5. **Enregistrer.** Montrer le message de succès, puis les boutons Annuler /
   Rétablir ou l’entrée créée dans l’historique.
6. **Montrer la conséquence.** Revenir à la vue projetée d’Aube : les deux
   parents candidats apparaissent avec leur incertitude et la citation. Finir
   par le HoloGraph public sur la même logique visuelle.

## Plan de capture

| Plan | Durée | Cadrage | Texte incrusté optionnel |
| --- | ---: | --- | --- |
| Vue projetée d’Aube | 5 s | recherche + quadrants | « Le read model avant édition » |
| Formulaire famille | 12 s | participants + `one_of` | « Un fait, plusieurs candidats » |
| Source | 8 s | auteur, œuvre, passage, consensus | « Provenance attachée au fait » |
| Erreur contrôlée | 7 s | panneau Check YAML | « Référence inconnue : écriture refusée » |
| Sauvegarde / historique | 8 s | statut + Annuler/Rétablir | « Changement validé et restaurable » |
| Projection finale | 10 s | arêtes candidates + source | « Projection automatique » |

## Critères d’acceptation

- aucune base ou source privée visible dans les listes, suggestions ou URLs ;
- aucune fenêtre de code : le récit porte sur le risque métier et sa réduction ;
- erreur réellement produite par l’Inspector, pas ajoutée au montage ;
- résolution minimale de 1280×720, zoom lisible et curseur calme ;
- export vidéo WebM/H.264 inférieur à 10 Mo, avec une image de couverture ;
- lien depuis le README vers le clip ou un GIF optimisé après publication.

L’environnement d’audit a permis de lancer l’outil, mais aucun navigateur
headless n’y était disponible pour produire proprement le clip. Le storyboard
est donc livré sans simuler une interface inexistante.
