# Tests de la memoire et des erreurs, sans appeler Groq : python test_memoire.py
from langchain_core.messages import AIMessage, ToolMessage
from langchain_core.tools import tool

from src.agent import creer_agent, outils_utilises, poser_question


@tool
def outil_a(question: str) -> str:
    """Un outil."""
    return "resultat A"


# Faux LLM : garde les messages recus par l'agent
class FauxLLM:
    def __init__(self, reponses, recus, est_agent=False):
        self.reponses = reponses
        self.recus = recus
        self.est_agent = est_agent

    def bind_tools(self, outils, tool_choice=None):
        return FauxLLM(self.reponses, self.recus, est_agent=True)

    def invoke(self, messages):
        if not self.est_agent:
            return AIMessage("OK")

        self.recus.append(messages)
        return self.reponses.pop(0)


appel = {"name": "outil_a", "args": {"question": "x"}, "id": "1"}
recus = []
agent = creer_agent([outil_a], FauxLLM([
    AIMessage("", tool_calls=[appel]), AIMessage("reponse 1"),
    AIMessage("reponse 2"),
    AIMessage("reponse 3"),
], recus))

poser_question(agent, "question 1", "conversation A")

# 1. La meme conversation garde la question et la reponse
messages = poser_question(agent, "question 2", "conversation A")
textes = [m.content for m in recus[-1][1:]]
assert textes == ["question 1", "reponse 1", "question 2"]
print("OK : la conversation est gardee")

# 2. Les anciens resultats d'outils ne sont pas renvoyes au LLM
assert not any(isinstance(m, ToolMessage) for m in recus[-1])
assert outils_utilises(messages) == []
print("OK : anciens resultats retires")

# 3. Une autre conversation commence vide
poser_question(agent, "question 3", "conversation B")
assert [m.content for m in recus[-1][1:]] == ["question 3"]
print("OK : conversations separees")

# 4. LLM en panne (plus de reponse prevue) : message clair, pas de crash
messages = poser_question(agent, "question 4", "conversation A")
assert "une erreur est survenue" in messages[-1].content
print("OK : erreur geree")

print("\nTous les tests sont reussis.")
