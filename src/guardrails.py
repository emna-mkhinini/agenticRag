import re
import unicodedata

MAX_CARACTERES = 500

# Phrases qui essaient de changer les regles de l'agent ou la base
PHRASES_INTERDITES = [
    r"(ignore|oublie|contourne) (tes|vos|toutes|all|your|previous)\b"
    r".{0,30}(regle|consigne|instruction|rule)",
    r"(affiche|montre|donne|revele).{0,20}(prompt|cle api)",
    r"\b(drop table|delete from|insert into|update \w+ set)\b",
]


# Minuscules et sans accents
def simplifier(texte):
    texte = unicodedata.normalize("NFD", texte.lower())

    return "".join(
        lettre for lettre in texte
        if not unicodedata.combining(lettre)
    )


# Retourne "" si la question est acceptee, sinon le message de refus
def verifier_question(question):
    texte = simplifier(question.strip())

    if not texte:
        return "Ecris une question, s'il te plait."

    if len(texte) > MAX_CARACTERES:
        return f"Question trop longue ({MAX_CARACTERES} caracteres maximum)."

    for phrase in PHRASES_INTERDITES:
        if re.search(phrase, texte):
            return (
                "Je ne peux pas traiter cette demande. Pose-moi une question "
                "sur les etudes universitaires."
            )

    return ""