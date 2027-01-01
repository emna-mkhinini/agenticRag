# Tests de l'agent conseiller, sans Groq : python test_conseiller.py
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from src.conseiller import (
    calculer_objectifs, creer_conseiller, simuler_moyenne
)

# 1. Sarra a 9 : il lui manque 6 points (somme des coefficients = 6)
resultat = calculer_objectifs.invoke("Sarra Gharbi")
assert "moyenne actuelle 9.00" in resultat
assert "il faut 10.00 (+2.00 points)" in resultat  # Algorithmique
assert "il faut 12.00 (+3.00 points)" in resultat  # Mathematiques
assert "il faut 18.00 (+6.00 points)" in resultat  # Anglais
print("OK : notes a obtenir")

# 2. Amine a deja la moyenne
assert "deja atteinte" in calculer_objectifs.invoke("Amine Trabelsi")
print("OK : moyenne deja atteinte")

# 3. La simulation confirme l'objectif : 10 en Algorithmique donne 10
resultat = simuler_moyenne.invoke({
    "nom": "Sarra", "matiere": "algorithmique", "nouvelle_note": 10
})
assert "devient 10.00" in resultat
print("OK : simulation")


# 4. Etudiant inconnu : le conseiller recoit l'erreur et continue
class FauxLLM:
    def __init__(self, reponses):
        self.reponses = reponses

    def bind_tools(self, outils):
        return self

    def invoke(self, messages):
        return self.reponses.pop(0)


appel = {"name": "calculer_objectifs", "args": {"nom": "Inconnu"}, "id": "1"}
conseiller = creer_conseiller(FauxLLM([
    AIMessage("", tool_calls=[appel]),
    AIMessage("Je ne trouve pas cet etudiant."),
]))

messages = conseiller.invoke({"messages": [HumanMessage("?")]})["messages"]
erreurs = [m for m in messages if isinstance(m, ToolMessage)]
assert erreurs[0].status == "error"
assert messages[-1].content == "Je ne trouve pas cet etudiant."
print("OK : etudiant inconnu")

print("\nTous les tests sont reussis.")