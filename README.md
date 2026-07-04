# Iris — Import Apple Notes & Reminders dans Obsidian

Plugin Obsidian (macOS, application **desktop** uniquement) qui importe tes
**Notes Apple** et tes **Rappels Apple** dans ton coffre sous forme de fichiers
Markdown. La synchronisation est **unidirectionnelle** : Apple → Obsidian.
Côté Obsidian, les fichiers sont en lecture (tu peux les relire/réimporter, ils
ne sont jamais renvoyés vers les apps Apple).

## Comment ça marche

Le plugin exécute des scripts **JXA** (`osascript -l JavaScript`) qui
interrogent les applications Notes et Rappels, puis convertit le résultat :

- **Notes** → un fichier `.md` par note. Le contenu HTML d'Apple Notes est
  converti en Markdown (via [Turndown](https://github.com/mixmark-io/turndown)).
  La hiérarchie de dossiers d'Apple Notes est recréée (option activable).
- **Rappels** → par défaut, un fichier `.md` par liste, avec des cases à cocher
  compatibles avec le plugin [Tasks](https://publish.obsidian.md/tasks/) :

  ```markdown
  - [ ] Acheter du lait ⏫ 📅 2026-06-24
  - [x] Vieille tâche ✅ 2026-06-01
  ```

## Installation (depuis les sources)

> Pré-requis : [Node.js](https://nodejs.org) 18+ et un Mac.

```bash
git clone <ce-dépôt> iris
cd iris
npm install
npm run build      # génère main.js
```

Copie ensuite `main.js`, `manifest.json` (et `styles.css` s'il existe) dans le
dossier de plugins de ton coffre :

```
<TonCoffre>/.obsidian/plugins/iris-apple-import/
```

Puis active **Iris — Apple Notes & Reminders Import** dans
*Paramètres → Plugins tiers*.

Pour développer : `npm run dev` (recompile à chaque modification).

## Utilisation

- Clique sur l'icône ⬇️ dans la barre latérale, **ou**
- Ouvre la palette de commandes (`Cmd+P`) et choisis :
  - **Import Apple Notes**
  - **Import Apple Reminders**
  - **Import Apple Notes and Reminders**

### Autorisation macOS (important)

Au premier import, macOS demande l'autorisation pour qu'Obsidian **pilote**
Notes et Rappels. Accepte la demande. Si tu l'as refusée par erreur, va dans :

*Réglages Système → Confidentialité et sécurité → Automatisation → Obsidian*

et coche **Notes** et **Rappels**.

### Pièces jointes (Full Disk Access)

Si tu actives **Export note attachments**, le plugin copie les images et
fichiers attachés de tes notes dans un dossier du coffre et les intègre avec
`![[…]]`. Les fichiers d'Apple Notes vivent dans un conteneur protégé : il faut
donner à Obsidian un **Accès complet au disque** :

*Réglages Système → Confidentialité et sécurité → Accès complet au disque →
Obsidian* (puis redémarre Obsidian).

Sans cette autorisation, le texte est importé normalement mais les pièces
jointes sont ignorées (un avertissement s'affiche).

### Base de données des notes (Obsidian Bases)

Le plugin peut générer un fichier **`.base`** — une base de données native
d'Obsidian (cœur **Bases**, Obsidian 1.9+) — qui regroupe **toutes tes notes et
rappels importés** dans des vues tableau triables et filtrables :

- **All notes** : toutes les notes, avec titre, dossier Apple, dates de
  création et de modification (triées par modification récente) ;
- **Recent notes** : les 25 dernières notes modifiées ;
- **Reminders** : les rappels, avec liste, échéance et statut.

Les vues s'appuient sur le frontmatter YAML écrit à l'import (`source`,
`title`, `apple_folder`, `created`, `modified`…). Si le frontmatter est
désactivé, le filtre retombe sur les dossiers d'import.

- Le fichier (par défaut `Apple Notes database.base`, à la racine du coffre)
  est **créé automatiquement après un import** s'il n'existe pas. Il n'est
  jamais écrasé automatiquement : tes personnalisations de vues faites dans
  Obsidian sont conservées.
- Pour le régénérer depuis zéro : commande **Rebuild notes database (.base)**
  dans la palette (`Cmd+P`).
- Ouvre le fichier dans Obsidian pour parcourir la base ; tu peux y ajouter tes
  propres vues, filtres, tris et colonnes.

### Synchronisation automatique

Tu peux importer automatiquement, sans rien cliquer :

- **Sync on startup** : un import est lancé au démarrage d'Obsidian.
- **Sync interval (minutes)** : réimport périodique (0 = désactivé).
- **What to auto-sync** : notes, rappels, ou les deux.

Les imports automatiques sont silencieux quand rien ne change ; sinon un bref
message récapitule. Deux imports ne se chevauchent jamais.

## Paramètres

| Paramètre | Par défaut | Description |
|---|---|---|
| Dossier des notes | `Apple Notes` | Où écrire les notes importées |
| Préserver la hiérarchie | activé | Recrée les dossiers d'Apple Notes |
| Ajouter du frontmatter | activé | Stocke l'id Apple, le dossier et les dates en YAML |
| Dossier des rappels | `Apple Reminders` | Où écrire les rappels importés |
| Un fichier par liste | activé | Sinon, un fichier par rappel |
| Inclure les rappels terminés | activé | Importe aussi les rappels cochés |
| Exporter les pièces jointes | désactivé | Copie images/fichiers des notes (Accès complet au disque requis) |
| Dossier des pièces jointes | `Apple Notes/_attachments` | Où copier les pièces jointes |
| Générer la base de données (.base) | activé | Crée une base Obsidian (Bases) de toutes les notes et rappels importés |
| Chemin du fichier .base | `Apple Notes database.base` | Où écrire la base de données |
| Sync au démarrage | désactivé | Import automatique au lancement d'Obsidian |
| Intervalle de sync (min) | `0` | Réimport périodique ; 0 = désactivé |
| Cible de l'auto-sync | les deux | Notes, rappels, ou les deux |
| Écraser les fichiers existants | activé | Réimporter rafraîchit les fichiers (Apple fait foi) |

## Limites connues

- **macOS uniquement.** Les apps Notes/Rappels Apple ne sont pas accessibles
  par script sur iOS ni sur les autres OS.
- Synchronisation **unidirectionnelle** : les modifications faites dans Obsidian
  ne remontent pas vers Apple.
- L'export des pièces jointes repère les fichiers **par nom** dans le conteneur
  d'Apple Notes ; en cas de noms identiques, c'est le premier trouvé qui est
  utilisé. Nécessite l'Accès complet au disque.
- Un gros volume de notes peut prendre quelques secondes (un Apple event par
  propriété, lecture optimisée en lot ; l'export des pièces jointes ajoute un
  événement par note).

## Licence

MIT
