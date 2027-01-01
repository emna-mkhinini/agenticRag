# Compare le RAG classique et l'agent : python comparaison.py
#
# Questions : evaluation/questions.json
# Resultats : evaluation/resultats.json
# Si le quota Groq s'arrete, relancer la commande plus tard :
# les questions deja faites sont gardees.
import json
import time
from contextvars import ContextVar
from pathlib import Path

from langchain_core.callbacks import BaseCallbackHandler
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.tracers.context import register_configure_hook

from src.agent import creer_agent, creer_llm, outils_utilises, poser_question
from src.context import build_context, build_prompt, expand_context
from src.doc_tool import bm25, chunks, index, model, rechercher_documents
from src.hybrid_search import hybrid_search

QUESTIONS = Path("evaluation/questions.json")
RESULTATS = Path("evaluation/resultats.json")


# Compte les appels au LLM, les tokens et le temps d'attente
class Compteur(BaseCallbackHandler):
    def __init__(self):
        self.appels = 0
        self.tokens_entree = 0
        self.tokens_sortie = 0
        self.attente = 0.0
        self.debuts = {}

    def on_chat_model_start(self, serialized, messages, *, run_id, **kwargs):
        self.debuts[run_id] = time.time()

    def on_llm_end(self, response, *, run_id, **kwargs):
        message = response.generations[0][0].message
        usage = message.usage_metadata
        calcul = message.response_metadata["token_usage"]["total_time"]

        self.appels += 1
        self.tokens_entree += usage["input_tokens"]
        self.tokens_sortie += usage["output_tokens"]

        # Le quota gratuit de Groq fait attendre : on retire cette attente
        self.attente += time.time() - self.debuts.pop(run_id) - calcul


# Permet de compter aussi les appels faits dans les outils
compteur_actif = ContextVar("compteur_actif", default=None)
register_configure_hook(compteur_actif, inheritable=True)


# RAG classique : une recherche, puis un seul appel au LLM
def repondre_classique(llm, question):
    resultats = hybrid_search(
        question, model, index, chunks, bm25, top_k=5
    )
    contexte = build_context(expand_context(resultats, chunks))

    reponse = llm.invoke([
        SystemMessage(
            "Tu es un assistant universitaire. "
            "Respecte les instructions du prompt. "
            "Utilise uniquement le contexte fourni."
        ),
        HumanMessage(build_prompt(question, contexte))
    ])

    return reponse.content, ["rechercher_documents"]


def repondre_agent(agent, question, identifiant):
    # Une conversation par question : pas de memoire entre les questions
    messages = poser_question(agent, question, identifiant)

    return messages[-1].content, outils_utilises(messages)


# Lance une question et mesure le temps, les tokens et les appels
def mesurer(fonction, *arguments):
    compteur = Compteur()
    compteur_actif.set(compteur)
    debut = time.time()

    reponse, outils = fonction(*arguments)

    duree = time.time() - debut
    compteur_actif.set(None)

    if "une erreur est survenue" in reponse:
        raise RuntimeError("Le LLM n'a pas repondu")

    return {
        "reponse": reponse,
        "outils": outils,
        "temps": round(duree - compteur.attente, 2),
        "attente": round(compteur.attente, 2),
        "appels_llm": compteur.appels,
        "tokens_entree": compteur.tokens_entree,
        "tokens_sortie": compteur.tokens_sortie,
    }


def main():
    questions = json.loads(QUESTIONS.read_text(encoding="utf-8"))
    llm = creer_llm()
    modele = llm.model_name
    resultats = {}

    if RESULTATS.exists():
        resultats = json.loads(RESULTATS.read_text(encoding="utf-8"))

    # Partie "documents" : l'agent a la meme source que le RAG classique
    # Partie "toutes" : l'agent a aussi SQL et le Web
    agents = {
        "documents": creer_agent([rechercher_documents], llm),
        "toutes": creer_agent(llm=llm),
    }

    model.encode(["test"])  # le premier calcul est lent, on ne le mesure pas

    for question in questions:
        texte = question["question"]
        agent = agents[question["partie"]]

        essais = {
            "classique": (repondre_classique, llm, texte),
            "agent": (repondre_agent, agent, texte, question["id"]),
        }

        for systeme, essai in essais.items():
            cle = f"{question['id']}-{systeme}"

            if cle in resultats:
                if resultats[cle]["modele"] != modele:
                    print("Arret : resultats.json vient d'un autre modele.")
                    return
                continue

            try:
                mesure = mesurer(*essai)
            except Exception as erreur:
                print(f"Arret a {cle} : {erreur}")
                print("Relance la commande plus tard pour continuer.")
                return

            resultats[cle] = {
                **question, "systeme": systeme, "modele": modele, **mesure
            }

            RESULTATS.write_text(
                json.dumps(resultats, ensure_ascii=False, indent=2),
                encoding="utf-8"
            )

            print(
                f"{cle} : {mesure['temps']} s, "
                f"{mesure['appels_llm']} appels, "
                f"{mesure['tokens_entree'] + mesure['tokens_sortie']} tokens",
                flush=True
            )

    print("Comparaison terminee.")


if __name__ == "__main__":
    main()
