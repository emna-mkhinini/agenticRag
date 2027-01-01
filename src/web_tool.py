
from ddgs import DDGS
from langchain_core.tools import tool


@tool
def rechercher_web(question: str) -> str:
    """Cherche sur Internet des informations recentes ou externes :
    actualites, dates, sites officiels. A utiliser quand les documents
    et la base de donnees ne suffisent pas."""

    regions = ["fr-fr", "wt-wt"]

    for region in regions:
        try:
            with DDGS(timeout=20) as ddgs:
                resultats = ddgs.text(
                    question,
                    region=region,
                    max_results=4
                )

            if resultats:
                passages = []

                for resultat in resultats:
                    passages.append(
                        f"Titre : {resultat.get('title', 'Non disponible')}\n"
                        f"Source : {resultat.get('href', 'Non disponible')}\n"
                        f"Contenu : {resultat.get('body', 'Non disponible')}"
                    )

                return "\n-------------------\n".join(passages)

        except Exception as erreur:
            print(f"Recherche echouee ({region}) : {erreur}")
            continue

    return "Aucun resultat trouve sur le Web apres plusieurs tentatives."


if __name__ == "__main__":
    question = "orientation universitaire Tunisie site officiel"

    print("\n=== TEST DE L'OUTIL WEB ===\n")
    print(rechercher_web.invoke(question))
