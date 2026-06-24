#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genere un classeur Excel propre, formate et actualisable a partir de marches.json."""
import json
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, NamedStyle
from openpyxl.utils import get_column_letter

OUT = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(OUT, "donnees", "marches.json"), encoding="utf-8"))

NAVY = "1F3B57"; HEAD = "2A5A7A"; LIGHT = "DCE9F2"; ZEBRA = "F2F7FB"
C = {"C1": "F4C7B8", "C2": "C5E6E0", "C3": "F7E2A8"}
thin = Side(style="thin", color="B5C7D6")
border = Border(left=thin, right=thin, top=thin, bottom=thin)
white_bold = Font(bold=True, color="FFFFFF", size=11)
center = Alignment(horizontal="center", vertical="center", wrap_text=True)
left = Alignment(horizontal="left", vertical="center", wrap_text=True)
right = Alignment(horizontal="right", vertical="center")

wb = Workbook()


def header_row(ws, row, headers, fill=HEAD):
    for j, h in enumerate(headers, start=1):
        c = ws.cell(row=row, column=j, value=h)
        c.font = white_bold; c.fill = PatternFill("solid", fgColor=fill)
        c.alignment = center; c.border = border


def title_block(ws, title, sub):
    ws.merge_cells("A1:H1")
    ws["A1"] = title; ws["A1"].font = Font(bold=True, size=15, color="FFFFFF")
    ws["A1"].fill = PatternFill("solid", fgColor=NAVY); ws["A1"].alignment = center
    ws.merge_cells("A2:H2")
    ws["A2"] = sub; ws["A2"].font = Font(italic=True, size=10, color=NAVY)
    ws["A2"].alignment = Alignment(horizontal="left")
    ws.row_dimensions[1].height = 30


# ---------------------------------------------------------------- Feuille 1 : Synthese
ws = wb.active; ws.title = "Synthese"
title_block(ws, data["meta"]["titre"], data["meta"]["organisme"] + "  —  Analyse du " + data["meta"]["date_analyse"])
g = data["global"]
row = 4
ws.cell(row=row, column=1, value="INDICATEURS GLOBAUX").font = Font(bold=True, size=12, color=NAVY)
row += 1
kpis = [
    ("Nombre de marches suivis", g["nb_marches"], "0"),
    ("Montant initial total (MAD)", g["montant_initial"], "# ##0.00"),
    ("Montant engage total (MAD)", g["montant_engage"], "# ##0.00"),
    ("Montant paye (cumul DP) (MAD)", g["montant_paye"], "# ##0.00"),
    ("Reste a payer (MAD)", g["reste_a_payer"], "# ##0.00"),
    ("Avenants cumules (MAD)", g["avenant"], "# ##0.00"),
    ("Taux d'avenant moyen", g["taux_avenant"], "0.0%"),
    ("Taux d'avancement FINANCIER global", g["taux_financier"], "0.0%"),
    ("Taux d'avancement PHYSIQUE global (indicatif)", g["taux_physique_pondere"] / 100, "0.0%"),
]
for lab, val, fmt in kpis:
    ws.cell(row=row, column=1, value=lab).font = Font(bold=True)
    c = ws.cell(row=row, column=3, value=val); c.number_format = fmt
    c.alignment = right; c.fill = PatternFill("solid", fgColor=LIGHT)
    ws.cell(row=row, column=1).border = border; c.border = border
    row += 1

row += 1
ws.cell(row=row, column=1, value="SYNTHESE PAR COMPOSANTE").font = Font(bold=True, size=12, color=NAVY)
row += 1
heads = ["Composante", "Nb", "Montant initial", "Montant engage", "Paye", "Reste a payer", "Tx financier", "Tx physique*"]
header_row(ws, row, heads)
row += 1
for comp in data["composantes"]:
    a = comp["agregats"]
    vals = [comp["nom"], a["nb_marches"], a["montant_initial"], a["montant_engage"],
            a["montant_paye"], a["reste_a_payer"], a["taux_financier"], a["taux_physique_pondere"] / 100]
    for j, v in enumerate(vals, start=1):
        c = ws.cell(row=row, column=j, value=v); c.border = border
        c.fill = PatternFill("solid", fgColor=C[comp["code"]])
        if j == 1: c.alignment = left
        elif j == 2: c.alignment = center
        elif j in (7, 8): c.number_format = "0.0%"; c.alignment = right
        else: c.number_format = "# ##0.00"; c.alignment = right
    row += 1
# total
tot = ["TOTAL", g["nb_marches"], g["montant_initial"], g["montant_engage"], g["montant_paye"],
       g["reste_a_payer"], g["taux_financier"], g["taux_physique_pondere"] / 100]
for j, v in enumerate(tot, start=1):
    c = ws.cell(row=row, column=j, value=v); c.font = white_bold
    c.fill = PatternFill("solid", fgColor=NAVY); c.border = border
    if j in (7, 8): c.number_format = "0.0%"
    elif j >= 3: c.number_format = "# ##0.00"
    c.alignment = right if j >= 3 else center
row += 2
ws.cell(row=row, column=1, value="* Taux physique : valeur indicative (statuts textuels convertis via une echelle de phases).").font = Font(italic=True, size=9, color="7A7A7A")
row += 1
ws.cell(row=row, column=1, value="Regle : Taux financier = cumul des Decomptes Provisoires / Montant engage.").font = Font(italic=True, size=9, color="7A7A7A")
for col, w in zip("ABCDEFGH", [42, 8, 18, 18, 16, 16, 12, 12]):
    ws.column_dimensions[col].width = w
ws.freeze_panes = "A4"

# ---------------------------------------------------------------- Feuille 2 : Donnees nettoyees
ws2 = wb.create_sheet("Donnees nettoyees")
title_block(ws2, "Base de donnees nettoyee & structuree", "1 ligne = 1 marche — base actualisable pour le suivi")
heads = ["Composante", "Marche N°", "Objet", "Entreprise", "Montant initial", "Montant engage",
         "CP", "CE", "Avenant", "Nb DP", "Montant paye", "Reste a payer",
         "Tx financier", "Avanc. physique", "Phase", "Statut physique (texte)"]
header_row(ws2, 4, heads)
r = 5
for m in data["marches"]:
    vals = [m["composante_nom"], m["num_marche"], m["objet"], m["entreprise"],
            m["montant_initial"], m["montant_engage"], m["cp"], m["ce"], m["avenant"],
            m["nb_decomptes"], m["montant_paye"], m["reste_a_payer"], m["taux_financier"],
            (m["avancement_physique_pct"] / 100 if m["avancement_physique_pct"] is not None else None),
            m["phase"], m["statut_physique_texte"] or ""]
    fillc = C[m["composante"]]
    for j, v in enumerate(vals, start=1):
        c = ws2.cell(row=r, column=j, value=v); c.border = border
        c.fill = PatternFill("solid", fgColor=fillc if j == 1 else (ZEBRA if r % 2 else "FFFFFF"))
        if j in (5, 6, 7, 8, 9, 11, 12): c.number_format = "# ##0.00"; c.alignment = right
        elif j == 13 or j == 14: c.number_format = "0.0%"; c.alignment = right
        elif j == 10: c.alignment = center
        else: c.alignment = left
    r += 1
for col, w in zip("ABCDEFGHIJKLMNOP", [26, 20, 44, 26, 15, 15, 13, 13, 13, 7, 15, 15, 11, 13, 22, 40]):
    ws2.column_dimensions[col].width = w
ws2.freeze_panes = "C5"
ws2.auto_filter.ref = "A4:P" + str(r - 1)

# ---------------------------------------------------------------- Feuille 3 : Decomptes (paiements)
ws3 = wb.create_sheet("Decomptes (paiements)")
title_block(ws3, "Historique des decomptes provisoires (DP)", "Detail des paiements par marche")
header_row(ws3, 4, ["Composante", "Marche N°", "Entreprise", "Decompte", "Date", "Montant (MAD)"])
r = 5
for m in data["marches"]:
    pays = [p for p in m["paiements"] if p["montant"]]
    if not pays:
        c = ws3.cell(row=r, column=1, value=m["composante_nom"]); c.border = border
        ws3.cell(row=r, column=2, value=m["num_marche"]).border = border
        ws3.cell(row=r, column=3, value=m["entreprise"]).border = border
        ws3.cell(row=r, column=4, value="(aucun decompte paye)").border = border
        r += 1; continue
    for p in pays:
        ws3.cell(row=r, column=1, value=m["composante_nom"]).border = border
        ws3.cell(row=r, column=2, value=m["num_marche"]).border = border
        ws3.cell(row=r, column=3, value=m["entreprise"]).border = border
        ws3.cell(row=r, column=4, value=p["dp"]).border = border
        ws3.cell(row=r, column=5, value=p["date"]).border = border
        c = ws3.cell(row=r, column=6, value=p["montant"]); c.number_format = "# ##0.00"; c.alignment = right; c.border = border
        r += 1
for col, w in zip("ABCDEF", [26, 20, 28, 12, 14, 18]):
    ws3.column_dimensions[col].width = w
ws3.freeze_panes = "A5"

# ---------------------------------------------------------------- Feuille 4 : Anomalies
ws4 = wb.create_sheet("Anomalies & vigilance")
title_block(ws4, "Anomalies, incoherences & points de vigilance", "Elements a verifier / actualiser au prochain point de suivi")
header_row(ws4, 4, ["Marche N°", "Type d'anomalie", "Detail", "Severite"])
r = 5
sevfill = {"haute": "F4B7BE", "moyenne": "FBE3A1", "faible": "E3E9EF"}
for a in data["anomalies"]:
    ws4.cell(row=r, column=1, value=a["marche"]).border = border
    ws4.cell(row=r, column=2, value=a["type"]).border = border
    c3 = ws4.cell(row=r, column=3, value=a["detail"]); c3.border = border; c3.alignment = left
    c4 = ws4.cell(row=r, column=4, value=a["severite"]); c4.border = border; c4.alignment = center
    c4.fill = PatternFill("solid", fgColor=sevfill.get(a["severite"], "FFFFFF"))
    r += 1
for col, w in zip("ABCD", [20, 34, 64, 12]):
    ws4.column_dimensions[col].width = w
ws4.freeze_panes = "A5"

path = os.path.join(OUT, "donnees", "marches_DPA_nettoye.xlsx")
wb.save(path)
print("Classeur Excel ecrit:", path)
print("Feuilles:", wb.sheetnames)
