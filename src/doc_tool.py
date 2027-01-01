from langchain_core.tools import tool

from src.context import build_context, expand_context
from src.embeddings import load_embedding_model
from src.hybrid_search import create_bm25, hybrid_search
from src.vector_store import load_index

# Charges une seule fois au demarrage
model = load_embedding_model()
index, chunks = load_index()
bm25 = create_bm25(chunks)


@tool
def rechercher_documents(question: str) -> str:
    """Cherche dans les documents officiels PDF : lois, regles de passage,
    evaluation et regime de la licence. A utiliser pour les reglements."""

    resultats = hybrid_search(
        question, model, index, chunks, bm25, top_k=3
    )

    if not resultats:
        return "Aucun passage trouve dans les documents."

    return build_context(expand_context(resultats, chunks))


# Essai manuel : python -m src.doc_tool
if __name__ == "__main__":
    print(rechercher_documents.invoke(
        "Quelles sont les conditions de passage en deuxieme annee ?"
    ))