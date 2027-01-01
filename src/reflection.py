from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

PROMPT_REFLECTION = """
Tu verifies la reponse d'un assistant universitaire.

Compare la reponse aux resultats des outils :
1. Compare chaque chiffre de la reponse au meme chiffre dans les resultats.
   Un seul chiffre different est une erreur, meme si la conclusion est juste.
2. Les noms, les regles et la conclusion doivent suivre les resultats.
3. Toutes les parties de la question doivent avoir une reponse.

Dire qu'une information est introuvable est une bonne reponse.
Refuser une question hors sujet est aussi une bonne reponse.

Si tout est correct, ecris seulement : OK
Sinon, ecris : CORRIGER : puis le probleme en une phrase.
"""


# Retourne "" si la reponse est correcte, sinon le probleme trouve
def verifier_reponse(llm, messages):

    # Garder seulement les messages de la derniere question
    debut = max(
        i for i, message in enumerate(messages)
        if isinstance(message, HumanMessage)
    )

    question = messages[debut].content
    reponse = messages[-1].content

    resultats = "\n\n".join(
        message.content for message in messages[debut:]
        if isinstance(message, ToolMessage)
    )

    try:
        avis = llm.invoke([
            SystemMessage(PROMPT_REFLECTION),
            HumanMessage(
                f"QUESTION :\n{question}\n\n"
                f"RESULTATS DES OUTILS :\n{resultats or 'aucun'}\n\n"
                f"REPONSE A VERIFIER :\n{reponse}"
            )
        ]).content.strip()

    except Exception as erreur:
        # La verification a echoue : on garde la reponse
        print(f"Reflection impossible : {erreur}")
        return ""

    if avis.upper().startswith("CORRIGER"):
        return avis

    return ""