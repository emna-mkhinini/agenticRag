# Tests de la reflection, sans appeler Groq : python test_reflection.py
from langchain_core.messages import AIMessage
from langchain_core.tools import tool

from src.agent import creer_agent, poser_question


@tool
def outil_a(question: str) -> str:
    """Un outil."""
    return "moyenne : 9"


# Faux LLM : reponses de l'agent et avis de la reflection, dans l'ordre
class FauxLLM:
    def __init__(self, reponses, avis):
        self.reponses = reponses
        self.avis = avis
        self.est_agent = False

    def bind_tools(self, outils, tool_choice=None):
        copie = FauxLLM(self.reponses, self.avis)
        copie.est_agent = True
        return copie

    def invoke(self, messages):
        liste = self.reponses if self.est_agent else self.avis
        return AIMessage(liste.pop(0))


def lancer(reponses, avis):
    llm = FauxLLM(reponses, avis)
    messages = poser_question(creer_agent([outil_a], llm), "question")
    return [m.content for m in messages if isinstance(m, AIMessage)]


# 1. Bonne reponse : elle est gardee
assert lancer(["moyenne 9"], ["OK"]) == ["moyenne 9"]
print("OK : bonne reponse gardee")

# 2. Mauvaise reponse : elle est remplacee
assert lancer(
    ["moyenne 15", "moyenne 9"], ["CORRIGER : la moyenne est 9"]
) == ["moyenne 9"]
print("OK : mauvaise reponse corrigee")

# 3. Une seule correction : pas de boucle infinie
assert lancer(
    ["faux 1", "faux 2", "faux 3"], ["CORRIGER : x", "CORRIGER : x"]
) == ["faux 2"]
print("OK : une seule correction")

print("\nTous les tests sont reussis.")