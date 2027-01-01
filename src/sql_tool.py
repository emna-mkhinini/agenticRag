import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.tools import tool
from langchain_groq import ChatGroq

load_dotenv()

BASE = Path(__file__).resolve().parent.parent / "database" / "uniguide.db"

MAX_LIGNES = 30

PROMPT_SQL = """
Tu ecris des requetes SQLite.

Tables disponibles :
{schema}

Regles :
1. Ecris une seule requete SELECT, sans explication.
2. Utilise les jointures quand il faut plusieurs tables.
3. Pour une moyenne generale, utilise les coefficients :
   SUM(note * coefficient) * 1.0 / SUM(coefficient)
4. Pour chercher un nom, utilise LIKE '%nom%'.
5. Si les tables ne permettent pas de repondre,
   ecris seulement : IMPOSSIBLE

Question : {question}
{correction}
"""


# Connexion en lecture seule
def ouvrir_base():
    return sqlite3.connect(f"{BASE.as_uri()}?mode=ro", uri=True)


# Structure des tables, donnee au LLM
def lire_schema():
    connexion = ouvrir_base()

    try:
        lignes = connexion.execute(
            "SELECT sql FROM sqlite_master WHERE type = 'table'"
        ).fetchall()
    finally:
        connexion.close()

    return "\n".join(ligne[0] for ligne in lignes)


# Le LLM transforme la question en requete SQL
def generer_sql(question, correction=""):
    llm = ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        temperature=0
    )

    prompt = PROMPT_SQL.format(
        schema=lire_schema(),
        question=question,
        correction=correction
    )

    texte = llm.invoke(prompt).content

    # Le LLM ajoute parfois ```sql ... ```
    texte = texte.replace("```sql", "").replace("```", "")

    return texte.strip()


# Execution de la requete
def executer_sql(requete):
    if not requete.lower().startswith("select"):
        raise ValueError("Seules les requetes SELECT sont autorisees")

    connexion = ouvrir_base()

    try:
        curseur = connexion.execute(requete)
        colonnes = [colonne[0] for colonne in curseur.description]
        lignes = curseur.fetchmany(MAX_LIGNES)
    finally:
        connexion.close()

    return [dict(zip(colonnes, ligne)) for ligne in lignes]


@tool
def rechercher_sql(question: str) -> str:
    """Interroge la base de donnees des etudiants : filieres, capacites,
    niveaux, credits valides, notes et moyennes. A utiliser pour les chiffres et les
    informations sur un etudiant ou une filiere, pas pour les reglements."""

    correction = ""

    # Deux essais : si le SQL est faux, le LLM le corrige
    for essai in range(2):
        requete = ""

        try:
            requete = generer_sql(question, correction)

            if requete.upper().startswith("IMPOSSIBLE"):
                return "La base de donnees ne contient pas cette information."

            lignes = executer_sql(requete)

        except (sqlite3.Error, ValueError) as erreur:
            correction = (
                f"Ta requete precedente : {requete}\n"
                f"Erreur obtenue : {erreur}\n"
                "Corrige la requete."
            )
            continue

        except Exception as erreur:
            return f"Erreur de l'outil SQL : {erreur}"

        if not lignes:
            return f"Aucun resultat.\nRequete SQL : {requete}"

        resultat = "\n".join(str(ligne) for ligne in lignes)

        return (
            f"Source : base de donnees uniguide.db\n"
            f"Requete SQL : {requete}\n"
            f"Resultat :\n{resultat}"
        )

    return "Erreur : impossible de generer une requete SQL correcte."


# Essai manuel : python -m src.sql_tool
if __name__ == "__main__":
    for question in [
        "Quelle est la moyenne generale de Sarra Gharbi ?",
        "Combien d'etudiants y a-t-il dans chaque filiere ?",
        "Quels etudiants ont une moyenne superieure a 12 ?",
    ]:
        print("\nQuestion :", question)
        print(rechercher_sql.invoke(question))
