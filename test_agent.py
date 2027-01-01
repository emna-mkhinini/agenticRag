# Tests du graphe, sans appeler Groq : python test_agent.py
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool

from src.agent import MAX_RECHERCHES, creer_agent, outils_utilises, poser_question


@tool
def outil_a(question: str) -> str:
    """Premier outil."""
    return "resultat A"


@tool
def outil_b(question: str) -> str:
    """Outil en panne."""
    raise RuntimeError("panne")


def appel(nom, numero=1):
    return {"name": nom, "args": {"question": "x"}, "id": f"{nom}{numero}"}


# Faux LLM : donne les reponses prevues, dans l'ordre
class FauxLLM:
    def __init__(self, reponses, sans_outils=False):
        self.reponses = reponses
        self.sans_outils = sans_outils

    def bind_tools(self, outils, tool_choice=None):
        return FauxLLM(self.reponses, tool_choice == "none")

    def invoke(self, messages):
        if self.sans_outils:
            return AIMessage("fin")
        return self.reponses.pop(0)


def lancer(*reponses):
    agent = creer_agent([outil_a, outil_b], FauxLLM(list(reponses)))
    return poser_question(agent, "question")


# 1. Un outil, puis la reponse
messages = lancer(AIMessage("", tool_calls=[appel("outil_a")]), AIMessage("ok"))
assert outils_utilises(messages) == ["outil_a"]
assert messages[-1].content == "ok"
print("OK : un outil puis la reponse")

# 2. Deux outils, dont un en panne : l'agent continue
messages = lancer(
    AIMessage("", tool_calls=[appel("outil_a"), appel("outil_b")]),
    AIMessage("ok")
)
resultats = [m for m in messages if isinstance(m, ToolMessage)]
assert resultats[0].content == "resultat A"
assert resultats[1].status == "error"
assert messages[-1].content == "ok"
print("OK : deux outils, et une panne ne bloque pas l'agent")

# 3. Un LLM qui cherche sans arret est arrete par la limite
messages = lancer(*[
    AIMessage("", tool_calls=[appel("outil_a", i)]) for i in range(20)
])
assert len(outils_utilises(messages)) == MAX_RECHERCHES
assert messages[-1].content == "fin"
print("OK : limite d'iterations")

print("\nTous les tests sont reussis.")
