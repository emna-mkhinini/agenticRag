
# Agent UniGuide :
#
#   question -> agent -> reponse
#               |   ^
#               v   |
#              outils
#
import os

from dotenv import load_dotenv
from langchain_core.messages import (
    HumanMessage, RemoveMessage, SystemMessage
)
from langchain_groq import ChatGroq
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from src.reflection import verifier_reponse

load_dotenv()

# Nombre maximum de tours de recherche par question
MAX_RECHERCHES = 4
MAX_CORRECTIONS = 1

PROMPT_AGENT = """
Tu es UniGuide, un assistant sur les etudes universitaires en Tunisie.

Regles :
1. Choisis l'outil adapte. Utilise plusieurs outils si la question
   a plusieurs parties.
2. Reponds uniquement avec les resultats des outils. N'invente rien.
3. Si un resultat est vide ou insuffisant, reformule la recherche.
   Si tu ne trouves toujours rien, dis-le.
4. Pour savoir si un etudiant passe, cherche sa moyenne et ses credits
   valides dans la base, et la regle de passage dans les documents.
   Une seule condition remplie suffit pour passer.
5. Cite tes sources : document et page, base de donnees, ou lien Web.
6. Reponds en francais, clairement et brievement.
"""


# Etat du graphe : les messages + les compteurs
class Etat(MessagesState):
    recherches: int
    corrections: int


# Importes ici car l'outil documents charge un modele assez lourd
def charger_outils():
    from src.doc_tool import rechercher_documents
    from src.sql_tool import rechercher_sql
    from src.web_tool import rechercher_web

    return [rechercher_sql, rechercher_documents, rechercher_web]


def creer_llm():
    return ChatGroq(
        model=os.getenv("GROQ_MODEL", "openai/gpt-oss-20b"),
        temperature=0,
        max_retries=3
    )


def creer_agent(outils=None, llm=None):
    outils = outils or charger_outils()
    llm = llm or creer_llm()

    llm_avec_outils = llm.bind_tools(outils)
    llm_sans_outils = llm.bind_tools(outils, tool_choice="none")

    # Noeud 1 : le LLM choisit un outil ou donne la reponse
    def agent(etat):
        messages = [SystemMessage(PROMPT_AGENT)] + etat["messages"]

        if etat["recherches"] >= MAX_RECHERCHES:
            messages.append(SystemMessage(
                "Limite atteinte : reponds avec les resultats obtenus."
            ))
            reponse = llm_sans_outils.invoke(messages)
        else:
            reponse = llm_avec_outils.invoke(messages)

        recherches = etat["recherches"]

        if reponse.tool_calls:
            recherches += 1

        return {
            "messages": [reponse],
            "recherches": recherches
        }

    # Noeud 3 : verifie la reponse, et demande une correction si besoin
    def reflection(etat):
        probleme = verifier_reponse(llm, etat["messages"])

        if not probleme:
            return {}

        mauvaise = etat["messages"][-1]

        return {
            "messages": [
                RemoveMessage(id=mauvaise.id),
                SystemMessage(
                    f"Ta reponse precedente :\n{mauvaise.content}\n\n"
                    f"Verification : {probleme}\n"
                    "Cherche encore si necessaire, puis donne une reponse "
                    "corrigee, sans parler de cette verification."
                )
            ],
            "corrections": etat["corrections"] + 1
        }

    # Apres l'agent : lancer l'outil demande, verifier, ou terminer
    def choisir_suite(etat):
        if etat["messages"][-1].tool_calls:
            return "outils"

        if etat["corrections"] >= MAX_CORRECTIONS:
            return END

        return "reflection"

    # Apres la reflection : corriger, ou terminer
    def corriger_ou_finir(etat):
        if isinstance(etat["messages"][-1], SystemMessage):
            return "agent"

        return END

    graphe = StateGraph(Etat)

    graphe.add_node("agent", agent)

    # Noeud 2 : execute les outils demandes par le LLM
    graphe.add_node(
        "outils",
        ToolNode(outils, handle_tool_errors=True)
    )

    graphe.add_node("reflection", reflection)

    graphe.add_edge(START, "agent")

    graphe.add_conditional_edges(
        "agent",
        choisir_suite,
        ["outils", "reflection", END]
    )

    graphe.add_conditional_edges(
        "reflection",
        corriger_ou_finir,
        ["agent", END]
    )

    graphe.add_edge("outils", "agent")

    return graphe.compile()


# Pose une question et retourne tous les messages
def poser_question(agent, question):
    etat = agent.invoke({
        "messages": [HumanMessage(question)],
        "recherches": 0,
        "corrections": 0
    })

    return etat["messages"]


# Outils utilises, dans l'ordre
def outils_utilises(messages):
    return [
        appel["name"]
        for message in messages
        for appel in getattr(message, "tool_calls", [])
    ]


# Essai manuel : python -m src.agent
if __name__ == "__main__":
    agent = creer_agent()

    for question in [
        "Quelle est la moyenne generale de Sarra Gharbi ?",
        "Est-ce que Sarra Gharbi peut passer en deuxieme annee ?",
    ]:
        messages = poser_question(agent, question)

        print("\nQuestion :", question)
        print("Outils :", outils_utilises(messages))
        print("Reponse :", messages[-1].content)
