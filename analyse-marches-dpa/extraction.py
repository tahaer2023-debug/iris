#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Extraction, nettoyage et structuration de la base de donnees des marches publics
de la Direction Provinciale de l'Agriculture (DPA) d'Ouezzane.

Source : Situation d'avancement des marches UV en cours de realisation - DPA.
Sortie : donnees/marches.json (structure) + donnees/marches_nettoyes.csv (table a plat)
         + tableau-de-bord.html (genere par build_dashboard.py).

Regle metier validee : Taux financier = cumul des Decomptes Provisoires (DP) / Montant engage.
"""
import openpyxl
import json
import csv
import os

SRC = "/root/.claude/uploads/29cb7e8c-16fe-548a-8d6c-43a7e6489879/08c5079b-Situation_d_avancement_des_marche_s_UV_en_cours_de_re_alisation_DPA.xlsx"
OUT = os.path.dirname(os.path.abspath(__file__))


def num(v):
    return float(v) if isinstance(v, (int, float)) else None


def clean_text(v):
    if v is None:
        return None
    return " ".join(str(v).replace("\n", " ").split()).strip()


# ---------------------------------------------------------------------------
# Mapping des phases physiques : conversion d'un statut textuel en % indicatif
# afin d'homogeneiser la representation de l'avancement physique.
# ---------------------------------------------------------------------------
PHASE_SCALE = [
    ("Non demarre", 0),
    ("Installation de chantier", 10),
    ("Gros oeuvre", 35),
    ("Second oeuvre", 65),
    ("Finitions / Achevement", 88),
    ("Reception", 100),
]


def map_physique(raw):
    """Retourne (valeur_%, est_estimation, libelle_phase, texte_source)."""
    if raw is None:
        return (None, True, "Non renseigne", None)
    if isinstance(raw, (int, float)):
        pct = round(float(raw) * 100, 1) if raw <= 1 else round(float(raw), 1)
        # rattacher a une phase indicative
        phase = "Gros oeuvre"
        if pct <= 5:
            phase = "Installation de chantier"
        elif pct >= 95:
            phase = "Reception"
        return (pct, False, phase, None)
    t = clean_text(raw).lower()
    if "reception" in t or "récept" in t or "recept" in t:
        return (100.0, True, "Reception", clean_text(raw))
    if "second" in t:  # second oeuvre
        return (65.0, True, "Second oeuvre", clean_text(raw))
    if "installation" in t:
        return (10.0, True, "Installation de chantier", clean_text(raw))
    if "cop" in t:  # statut multi-cooperatives (marche 30)
        # 3 achevees (100%) + 2 en cours (50%) + 2 en determination (10%) / 7
        est = round((3 * 100 + 2 * 50 + 2 * 10) / 7, 1)
        return (est, True, "En cours (cooperatives)", clean_text(raw))
    return (None, True, "En cours", clean_text(raw))


# ---------------------------------------------------------------------------
# Composantes (sections du fichier source)
# ---------------------------------------------------------------------------
COMPONENTS = {
    "C1": {
        "code": "C1",
        "nom": "Programme lutte contre les effets d'incendie",
        "sous_titre": "Unites de valorisation du miel (Mielleries)",
        "couleur": "#e76f51",
        "rows": [8, 9],
    },
    "C2": {
        "code": "C2",
        "nom": "Souks",
        "sous_titre": "Marches et souks hebdomadaires",
        "couleur": "#2a9d8f",
        "rows": [11, 12, 13],
    },
    "C3": {
        "code": "C3",
        "nom": "Mise a niveau",
        "sous_titre": "Unites de conservation & locaux des cooperatives",
        "couleur": "#e9a000",
        "rows": [15, 16, 17],
    },
}

DP_COLS = [("I", "J"), ("K", "L"), ("M", "N"), ("O", "P"), ("Q", "R"), ("S", "T")]


def parse_date(v):
    if v is None:
        return None
    return clean_text(v)


def main():
    wb = openpyxl.load_workbook(SRC, data_only=True)
    ws = wb["Feuil1"]

    marches = []
    anomalies = []

    for comp in COMPONENTS.values():
        for r in comp["rows"]:
            num_marche = clean_text(ws[f"B{r}"].value)
            objet = clean_text(ws[f"C{r}"].value)
            entreprise = clean_text(ws[f"D{r}"].value)
            initial = num(ws[f"E{r}"].value)
            engage = num(ws[f"F{r}"].value)
            cp = num(ws[f"G{r}"].value)
            ce = num(ws[f"H{r}"].value)

            # Decomptes provisoires (paiements)
            paiements = []
            for idx, (ac, dc) in enumerate(DP_COLS, start=1):
                montant = num(ws[f"{ac}{r}"].value)
                date = parse_date(ws[f"{dc}{r}"].value)
                if montant is not None or date is not None:
                    paiements.append({"dp": f"DP{idx}", "montant": montant, "date": date})

            cumul_paye = sum(p["montant"] for p in paiements if p["montant"])
            taux_fin_src = num(ws[f"V{r}"].value)
            taux_fin = round(cumul_paye / engage, 4) if engage else 0.0
            reste = round(engage - cumul_paye, 2) if engage is not None else None

            phys_raw = ws[f"U{r}"].value
            phys_val, phys_est, phase, phys_txt = map_physique(phys_raw)

            avenant = round(engage - initial, 2) if (engage is not None and initial is not None) else None
            taux_avenant = round(avenant / initial, 4) if (avenant is not None and initial) else None

            # ---- detection d'anomalies / incoherences ----
            # 1. DP manquant dans la sequence (ex: DP1 puis DP3)
            labels_present = [int(p["dp"][2:]) for p in paiements if p["montant"]]
            if labels_present:
                expected = list(range(1, max(labels_present) + 1))
                gaps = [f"DP{n}" for n in expected if n not in labels_present]
                if gaps:
                    anomalies.append({
                        "marche": num_marche,
                        "type": "Sequence de decomptes non continue",
                        "detail": f"Decompte(s) absent(s) : {', '.join(gaps)} (les DP enregistres ne se suivent pas).",
                        "severite": "moyenne",
                    })
            # 2. CP/CE incoherents (CP+CE devrait = montant engage quand renseignes)
            if cp is not None and ce is not None:
                if abs((cp + ce) - engage) > 1:
                    anomalies.append({
                        "marche": num_marche,
                        "type": "CP + CE != Montant engage",
                        "detail": f"CP({cp:.2f}) + CE({ce:.2f}) = {cp+ce:.2f} != engage({engage:.2f}).",
                        "severite": "moyenne",
                    })
            elif (cp is None) ^ (ce is None):
                anomalies.append({
                    "marche": num_marche,
                    "type": "Champs budgetaires CP/CE incomplets",
                    "detail": "Un seul des deux credits (CP ou CE) est renseigne.",
                    "severite": "faible",
                })
            # 3. Avenant eleve (> 10%)
            if taux_avenant is not None and taux_avenant > 0.10:
                anomalies.append({
                    "marche": num_marche,
                    "type": "Avenant superieur a 10%",
                    "detail": f"Ecart engage/initial = +{taux_avenant*100:.1f}%.",
                    "severite": "faible",
                })
            # 4. Avancement physique seulement textuel
            if phys_est and phys_val is not None and not isinstance(phys_raw, (int, float)):
                anomalies.append({
                    "marche": num_marche,
                    "type": "Avancement physique non chiffre",
                    "detail": f"Statut renseigne en texte ('{phys_txt}') -> converti en {phys_val}% (indicatif).",
                    "severite": "faible",
                })

            marches.append({
                "composante": comp["code"],
                "composante_nom": comp["nom"],
                "num_marche": num_marche,
                "objet": objet,
                "entreprise": entreprise,
                "montant_initial": initial,
                "montant_engage": engage,
                "cp": cp,
                "ce": ce,
                "avenant": avenant,
                "taux_avenant": taux_avenant,
                "paiements": paiements,
                "nb_decomptes": len([p for p in paiements if p["montant"]]),
                "montant_paye": round(cumul_paye, 2),
                "reste_a_payer": reste,
                "taux_financier": taux_fin,
                "taux_financier_source": taux_fin_src,
                "avancement_physique_pct": phys_val,
                "avancement_physique_estime": phys_est,
                "phase": phase,
                "statut_physique_texte": phys_txt,
            })

    # ---- agregats par composante + global ----
    def agg(items):
        ini = sum(m["montant_initial"] or 0 for m in items)
        eng = sum(m["montant_engage"] or 0 for m in items)
        pay = sum(m["montant_paye"] or 0 for m in items)
        # physique pondere par l'engage (indicatif)
        num_phys = sum((m["montant_engage"] or 0) * (m["avancement_physique_pct"] or 0) for m in items)
        phys = round(num_phys / eng, 1) if eng else 0
        return {
            "nb_marches": len(items),
            "montant_initial": round(ini, 2),
            "montant_engage": round(eng, 2),
            "montant_paye": round(pay, 2),
            "reste_a_payer": round(eng - pay, 2),
            "taux_financier": round(pay / eng, 4) if eng else 0,
            "taux_physique_pondere": phys,
            "avenant": round(eng - ini, 2),
            "taux_avenant": round((eng - ini) / ini, 4) if ini else 0,
        }

    composantes_out = []
    for comp in COMPONENTS.values():
        items = [m for m in marches if m["composante"] == comp["code"]]
        composantes_out.append({**{k: comp[k] for k in ("code", "nom", "sous_titre", "couleur")},
                                "agregats": agg(items)})

    data = {
        "meta": {
            "titre": "Situation d'avancement des marches UV en cours de realisation",
            "organisme": "Direction Provinciale de l'Agriculture (DPA) d'Ouezzane",
            "date_analyse": "2026-06-24",
            "devise": "MAD (DH)",
            "regle_taux_financier": "Taux financier = cumul des Decomptes Provisoires / Montant engage",
            "note_composantes": ("Le fichier source regroupe les marches en 3 composantes reelles : "
                                 "Programme lutte contre les effets d'incendie (Mielleries), Souks, et Mise a niveau. "
                                 "Il ne contient pas de marches 'Pistes / PMH / Points d'eau'."),
        },
        "global": agg(marches),
        "composantes": composantes_out,
        "marches": marches,
        "anomalies": anomalies,
    }

    with open(os.path.join(OUT, "donnees", "marches.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    # CSV a plat
    with open(os.path.join(OUT, "donnees", "marches_nettoyes.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Composante", "Marche N", "Objet", "Entreprise", "Montant initial",
                    "Montant engage", "CP", "CE", "Avenant", "Taux avenant %",
                    "Nb decomptes", "Montant paye", "Reste a payer", "Taux financier %",
                    "Avancement physique %", "Physique estime", "Phase", "Statut physique (texte)"])
        for m in marches:
            w.writerow([
                m["composante_nom"], m["num_marche"], m["objet"], m["entreprise"],
                m["montant_initial"], m["montant_engage"], m["cp"], m["ce"],
                m["avenant"], round((m["taux_avenant"] or 0) * 100, 1),
                m["nb_decomptes"], m["montant_paye"], m["reste_a_payer"],
                round(m["taux_financier"] * 100, 1),
                m["avancement_physique_pct"], "oui" if m["avancement_physique_estime"] else "non",
                m["phase"], m["statut_physique_texte"] or "",
            ])

    # resume console
    g = data["global"]
    print("=== SYNTHESE GLOBALE ===")
    print(f"Marches: {g['nb_marches']}")
    print(f"Montant initial : {g['montant_initial']:,.2f} MAD")
    print(f"Montant engage  : {g['montant_engage']:,.2f} MAD")
    print(f"Montant paye    : {g['montant_paye']:,.2f} MAD")
    print(f"Reste a payer   : {g['reste_a_payer']:,.2f} MAD")
    print(f"Taux financier  : {g['taux_financier']*100:.1f}%")
    print(f"Taux physique(p): {g['taux_physique_pondere']:.1f}%")
    print(f"Avenants        : {g['avenant']:,.2f} MAD (+{g['taux_avenant']*100:.1f}%)")
    print(f"\nAnomalies detectees: {len(anomalies)}")
    for a in anomalies:
        print(f"  - [{a['severite']}] {a['marche']}: {a['type']}")
    print("\nFichiers ecrits: donnees/marches.json, donnees/marches_nettoyes.csv")


if __name__ == "__main__":
    main()
