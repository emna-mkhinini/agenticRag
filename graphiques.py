# Tableaux et graphiques de la comparaison : python graphiques.py
#
# Lit evaluation/resultats.json (mesures) et evaluation/notes.csv (notes)
# Ecrit evaluation/comparaison.md et deux images PNG
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt

DOSSIER = Path("evaluation")

SYSTEMES = ["classique", "agent"]
NOMS = {"classique": "RAG classique", "agent": "Agent"}
COULEURS = {"classique": "#257de0", "agent": "#f47230"}

PARTIES = {
    "documents": "Questions sur les documents",
    "toutes": "Questions qui demandent SQL ou le Web",
}


# Les notes sont de 0 (faux) a 2 (correct et complet)
def lire_notes():
    fichier = DOSSIER / "notes.csv"

    if not fichier.exists():
        return {}

    with open(fichier, encoding="utf-8-sig") as contenu:
        return {
            f"{ligne['id']}-{ligne['systeme']}": float(ligne["note"])
            for ligne in csv.DictReader(contenu)
        }


# Garde les questions faites par les deux systemes, pour comparer
# exactement les memes questions
def questions_completes(resultats, partie):
    numeros = [
        r["id"] for r in resultats.values()
        if r["partie"] == partie and r["systeme"] == "classique"
    ]

    return [n for n in numeros if f"{n}-agent" in resultats]


def moyenne(valeurs):
    return sum(valeurs) / len(valeurs)


# Calcule les moyennes de chaque systeme
def calculer(resultats, notes, numeros):
    mesures = {
        "Temps moyen (s)": lambda r: r["temps"],
        "Appels au LLM": lambda r: r["appels_llm"],
        "Tokens (entrée + sortie)":
            lambda r: r["tokens_entree"] + r["tokens_sortie"],
    }

    tableau = {}

    for nom, lire in mesures.items():
        tableau[nom] = {
            s: moyenne([lire(resultats[f"{n}-{s}"]) for n in numeros])
            for s in SYSTEMES
        }

    # La qualite est ajoutee seulement si toutes les notes existent
    if all(f"{n}-{s}" in notes for n in numeros for s in SYSTEMES):
        tableau["Qualité (note sur 2)"] = {
            s: moyenne([notes[f"{n}-{s}"] for n in numeros])
            for s in SYSTEMES
        }

    return tableau


# 2626.4 -> "2 626"   1.06 -> "1,06"
def ecrire_nombre(valeur):
    if valeur >= 100:
        return f"{valeur:,.0f}".replace(",", " ")

    return f"{valeur:.2f}".rstrip("0").rstrip(".").replace(".", ",")


# Une petite figure par mesure, car les unites sont differentes
def dessiner(tableau, titre, fichier):
    plt.rcParams["font.family"] = ["Segoe UI", "DejaVu Sans"]

    figure, axes = plt.subplots(
        len(tableau), 1, figsize=(7, 1.15 * len(tableau) + 0.7)
    )

    for axe, (nom, valeurs) in zip(axes, tableau.items()):
        # Une note est toujours dessinee sur 2
        maximum = 2 if "sur 2" in nom else max(valeurs.values())

        for ligne, systeme in enumerate(SYSTEMES):
            valeur = valeurs[systeme]
            axe.barh(ligne, valeur, height=0.5, color=COULEURS[systeme])
            axe.text(
                valeur + maximum * 0.015, ligne, ecrire_nombre(valeur),
                va="center", color="#191919", fontsize=10
            )

        axe.set_title(nom, loc="left", fontsize=10, color="#191919")
        axe.set_yticks(
            range(len(SYSTEMES)), [NOMS[s] for s in SYSTEMES],
            color="#666666", fontsize=9
        )
        axe.invert_yaxis()
        axe.set_xlim(0, maximum * 1.15)
        axe.set_xticks([])
        axe.tick_params(length=0)
        axe.spines[["top", "right", "bottom"]].set_visible(False)
        axe.spines["left"].set_color("#cccccc")

    figure.suptitle(
        titre, x=0.02, ha="left", fontsize=12,
        fontweight="bold", color="#191919"
    )
    figure.tight_layout()
    figure.savefig(DOSSIER / fichier, dpi=200, facecolor="white")
    plt.close(figure)


def main():
    resultats = json.loads(
        (DOSSIER / "resultats.json").read_text(encoding="utf-8")
    )
    notes = lire_notes()
    modele = next(iter(resultats.values()))["modele"]

    lignes = [
        "# RAG classique et agent : comparaison",
        "",
        f"Modèle : {modele}. Le temps ne compte pas l'attente due "
        "au quota gratuit de Groq.",
    ]

    for partie, titre in PARTIES.items():
        numeros = questions_completes(resultats, partie)

        if not numeros:
            continue

        tableau = calculer(resultats, notes, numeros)
        image = f"comparaison_{partie}.png"
        dessiner(tableau, f"{titre} ({len(numeros)} questions)", image)
        print(f"{titre} : {', '.join(numeros)}")

        lignes += [
            "",
            f"## {titre}",
            "",
            f"Moyennes sur {len(numeros)} questions : "
            f"{', '.join(numeros)}.",
            "",
            "| Mesure | RAG classique | Agent |",
            "|---|---:|---:|",
        ]

        for nom, valeurs in tableau.items():
            lignes.append(
                f"| {nom} | {ecrire_nombre(valeurs['classique'])} "
                f"| {ecrire_nombre(valeurs['agent'])} |"
            )

        lignes += ["", f"![{titre}]({image})"]

    (DOSSIER / "comparaison.md").write_text(
        "\n".join(lignes) + "\n", encoding="utf-8"
    )

    if not notes:
        print("Pas encore de notes : evaluation/notes.csv")


if __name__ == "__main__":
    main()
