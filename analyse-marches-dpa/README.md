# Analyse & suivi des marchés UV en cours — DPA Ouezzane

Analyse, nettoyage, structuration et **infographies interactives** de la base de
données *« Situation d'avancement des marchés UV en cours de réalisation »* de la
Direction Provinciale de l'Agriculture (DPA) d'Ouezzane.

---

## 📌 Point important sur le périmètre

La demande mentionnait trois composantes **« Pistes, PMH, Points d'eau »**.
Or le fichier source **ne contient pas** ces marchés. Il regroupe en réalité
**3 composantes**, qui structurent les trois infographies produites :

| # | Composante (réelle dans le fichier) | Contenu |
|---|--------------------------------------|---------|
| 1 | **Programme lutte contre les effets d'incendie** | Unités de valorisation du miel (mielleries) |
| 2 | **Souks** | Marchés et souks hebdomadaires |
| 3 | **Mise à niveau** | Unités de conservation & locaux des coopératives |

➡️ Si vous disposez d'un autre fichier contenant les marchés *Pistes / PMH /
Points d'eau*, transmettez-le : le même pipeline les traitera à l'identique.

---

## 📊 Synthèse globale (8 marchés)

| Indicateur | Valeur |
|---|---:|
| Marchés suivis | **8** |
| Montant initial | 70 966 778,62 MAD |
| Montant engagé | **75 023 302,91 MAD** |
| Montant payé (cumul DP) | 10 492 417,00 MAD |
| Reste à payer | **64 530 885,91 MAD** |
| Avenants cumulés | +4 056 524,29 MAD (+5,7 %) |
| **Taux d'avancement financier global** | **14,0 %** |
| Taux d'avancement physique global (indicatif) | ~25,8 % |

**Avancement par composante**

| Composante | Engagé | Payé | Tx financier | Tx physique* |
|---|---:|---:|---:|---:|
| 1 · Lutte incendie (mielleries) | 5,24 M | 2,27 M | **43,3 %** | 65,0 % |
| 2 · Souks | 61,41 M | 6,62 M | **10,8 %** | 20,7 % |
| 3 · Mise à niveau | 8,37 M | 1,60 M | **19,1 %** | 38,8 % |

\* indicatif (voir méthodologie).

---

## 🗂️ Contenu du dossier

| Fichier | Description |
|---|---|
| **`tableau-de-bord.html`** | **Infographie interactive autonome** (à ouvrir dans un navigateur). Fonctionne hors-ligne, sans aucune dépendance. |
| `donnees/marches_DPA_nettoye.xlsx` | Classeur Excel propre & formaté (Synthèse · Données nettoyées · Décomptes · Anomalies) — **base actualisable**. |
| `donnees/marches_nettoyes.csv` | Données à plat (séparateur `;`, UTF-8). |
| `donnees/marches.json` | Données structurées (source des infographies). |
| `extraction.py` | Pipeline d'extraction, nettoyage, calcul des indicateurs et détection d'anomalies. |
| `build_dashboard.py` | Génère `tableau-de-bord.html` à partir du JSON. |
| `export_excel.py` | Génère le classeur Excel formaté. |

### Ouvrir l'infographie
Ouvrez simplement **`tableau-de-bord.html`** dans Chrome / Edge / Firefox.
5 vues : *Synthèse globale*, les *3 composantes* (une infographie chacune) et
*Qualité des données*. Graphiques interactifs (survol, tri du tableau).

---

## 🧮 Méthodologie & règles de calcul

- **Taux financier = cumul des Décomptes Provisoires (DP1…DP6) / Montant engagé.**
  Recalculé et **vérifié égal** au taux du fichier source pour les 8 marchés.
- **Montant payé** = somme des décomptes provisoires enregistrés.
- **Reste à payer** = Montant engagé − Montant payé.
- **Avenant** = Montant engagé − Montant initial (et taux associé).
- **Taux physique** : repris tel quel s'il est chiffré ; sinon le **statut textuel**
  (« installation de chantier », « second œuvre », « réception »…) est converti en
  **% indicatif** via une échelle de phases standardisée
  (Installation 10 % · Gros œuvre 35 % · Second œuvre 65 % · Finitions 88 % · Réception 100 %).
  Le taux physique par composante est pondéré par le montant engagé.

## 🧹 Nettoyage appliqué
- Suppression des cellules fusionnées / lignes de titre → table à plat (1 ligne = 1 marché).
- Rattachement de chaque marché à sa composante.
- Normalisation des montants (numérique) et des dates (JJ/MM/AAAA).
- Reconstitution chronologique de l'historique des décomptes ; ruptures de séquence signalées.
- Homogénéisation de l'avancement physique (texte → % + phase).
- **Détection automatique de 12 anomalies / points de vigilance** (séquences de
  décomptes non continues, champs budgétaires CP/CE incomplets ou incohérents,
  avenants > 10 %, avancement physique non chiffré).

> **CP / CE** (Crédit de Paiement / Crédit d'Engagement) sont partiellement
> renseignés et non homogènes dans la source ; conservés à titre indicatif, ils ne
> servent pas de base au calcul des paiements.

---

## 🔄 Actualiser le suivi
1. Mettez à jour le fichier Excel source (ou `donnees/marches_DPA_nettoye.xlsx`).
2. Adaptez le chemin source dans `extraction.py` si besoin, puis exécutez :
   ```bash
   pip install openpyxl
   python3 extraction.py        # recalcule JSON + CSV + anomalies
   python3 build_dashboard.py   # régénère l'infographie HTML
   python3 export_excel.py      # régénère le classeur formaté
   ```
3. Rouvrez `tableau-de-bord.html`.
