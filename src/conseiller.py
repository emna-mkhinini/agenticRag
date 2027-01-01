# Agent conseiller : aide un etudiant a atteindre la moyenne.
# Il a son propre prompt et ses propres outils de calcul.
# L'agent principal l'appelle comme un outil.
import os

from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from src.sql_tool import ouvrir_base

load_dotenv()

MOYENNE_EXIGEE = 10

PROMPT_CONSEILLER = """
Tu es un conseiller universitaire. Tu aides un etudiant a progresser.

Regles :
1. Utilise tes outils pour tous les calculs. Ne calcule jamais toi-meme.
2. Donne la moyenne actuelle, puis les matieres a travailler en priorite,
   avec la note a obtenir dans chacune.
3. Conseille d'abord la matiere ou l'effort est le plus petit.
4. Precise que chaque calcul suppose que les autres notes ne changent pas.
5. Reponds en francais, en quelques lignes, avec un ton encourageant.
"""


# Retourne le nom complet et les notes : {matiere: (note, coefficient)}
def lire_notes(nom):
    connexion = ouvrir_base()

    try:
        lignes = connexion.execute(
            "SELECT e.nom, n.matiere, n.note, n.coefficient "
            "FROM etudiants e JOIN notes n ON n.etudiant_id = e.id "
            "WHERE e.nom LIKE ?",
            (f"%{nom}%",)
        ).fetchall()
    finally:
        connexion.close()

    noms = {ligne[0] for ligne in lignes}

    if len(noms) != 1:
        raise ValueError(f"{len(noms)} etudiant trouve pour '{nom}'")

    return noms.pop(), {ligne[1]: (ligne[2], ligne[3]) for ligne in lignes}


def calculer_moyenne(notes):
    total = sum(note * coefficient for note, coefficient in notes.values())

    return total / sum(coefficient for _, coefficient in notes.values())


@tool
def calculer_objectifs(nom: str) -> str:
    """Donne les notes d'un etudiant, sa moyenne, et la note a obtenir
    dans chaque matiere pour atteindre 10 de moyenne."""

    nom, notes = lire_notes(nom)
    moyenne = calculer_moyenne(notes)
    coefficients = sum(coefficient for _, coefficient in notes.values())
    points_manquants = (MOYENNE_EXIGEE - moyenne) * coefficients

    lignes = [f"{nom} : moyenne actuelle {moyenne:.2f}/20"]

    if points_manquants <= 0:
        lignes.append("La moyenne exigee est deja atteinte.")

    for matiere, (note, coefficient) in notes.items():
        ligne = f"- {matiere} (coefficient {coefficient}) : {note}/20"

        if points_manquants > 0:
            objectif = note + points_manquants / coefficient

            if objectif <= 20:
                ligne += (
                    f", il faut {objectif:.2f} "
                    f"(+{objectif - note:.2f} points)"
                )
            else:
                ligne += ", cette matiere seule ne suffit pas"

        lignes.append(ligne)

    return "\n".join(lignes)


@tool
def simuler_moyenne(nom: str, matiere: str, nouvelle_note: float) -> str:
    """Calcule la moyenne d'un etudiant si sa note change
    dans une matiere."""

    if not 0 <= nouvelle_note <= 20:
        raise ValueError("La note doit etre entre 0 et 20")

    nom, notes = lire_notes(nom)

    for existante in notes:
        if existante.lower() == matiere.lower():
            notes[existante] = (nouvelle_note, notes[existante][1])
            moyenne = calculer_moyenne(notes)

            return (
                f"{nom} : avec {nouvelle_note}/20 en {existante}, "
                f"la moyenne devient {moyenne:.2f}/20"
            )

    raise ValueError(f"Matieres possibles : {', '.join(notes)}")


def creer_conseiller(llm=None):
    outils = [calculer_objectifs, simuler_moyenne]

    llm = llm or ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        temperature=0,
        max_retries=3
    )
    llm_avec_outils = llm.bind_tools(outils)

    def conseiller(etat):
        messages = [SystemMessage(PROMPT_CONSEILLER)] + etat["messages"]

        return {"messages": [llm_avec_outils.invoke(messages)]}

    graphe = StateGraph(MessagesState)
    graphe.add_node("conseiller", conseiller)
    graphe.add_node("tools", ToolNode(outils, handle_tool_errors=True))
    graphe.add_edge(START, "conseiller")
    graphe.add_conditional_edges("conseiller", tools_condition)
    graphe.add_edge("tools", "conseiller")

    return graphe.compile()


@tool
def demander_conseiller(question: str) -> str:
    """Agent conseiller : explique a un etudiant comment atteindre la
    moyenne, quelle note obtenir dans une matiere, ou simule une nouvelle
    note. Donne toujours le nom de l'etudiant dans la question."""

    try:
        etat = creer_conseiller().invoke(
            {"messages": [HumanMessage(question)]},
            config={"recursion_limit": 10}
        )
    except Exception as erreur:
        return f"Erreur de l'agent conseiller : {erreur}"

    return etat["messages"][-1].content