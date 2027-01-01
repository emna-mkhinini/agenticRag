import json
from datetime import datetime
from pathlib import Path

FICHIER = Path(__file__).resolve().parent.parent / "logs" / "traces.jsonl"


# Liste des outils appeles et de leurs resultats
def lire_etapes(messages):
    etapes = []

    for message in messages:
        for appel in getattr(message, "tool_calls", []):
            etapes.append({
                "action": appel["name"],
                "recherche": appel["args"]
            })

        if message.type == "tool":
            etapes.append({
                "observation de": message.name,
                "resultat": message.content
            })

    return etapes


# Ajoute une ligne par question dans logs/traces.jsonl
def enregistrer_trace(question, messages, duree):
    trace = {
        "date": datetime.now().isoformat(timespec="seconds"),
        "question": question,
        "etapes": lire_etapes(messages),
        "reponse": messages[-1].content,
        "duree": round(duree, 2)
    }

    FICHIER.parent.mkdir(exist_ok=True)

    with open(FICHIER, "a", encoding="utf-8") as fichier:
        fichier.write(json.dumps(trace, ensure_ascii=False) + "\n")