# Répartition des tâches

| Étape | Emna | Ines |
|---|---|---|
| 1. Outils | Base SQL et `src/sql_tool.py` (lecture seule) | `src/doc_tool.py` (retriever) et `src/web_tool.py` |
| 2. Agent | Graphe LangGraph : état, choix des outils, limite d'itérations | Reflection : vérification et reformulation |
| 3. Sécurité et mémoire | Mémoire conversationnelle, gestion des erreurs | Guardrails, traçabilité |
| 4. Interface et tests | Tests SQL, mémoire, combinaison de sources | Interface Streamlit, tests Documents, Web, hors périmètre |
| 5. Comparaison | Temps, tokens, appels LLM, graphiques | Questions communes, qualité, hallucinations |
| 6. Rapport | Architecture, SQL, performances | Problématique, Documents/Web, tests, limites |
| 7. Bonus | Serveur MCP (+1) | Agent supplémentaire (+2) |

## Avancement

- [x] Emna : base SQL
- [x] Emna : `src/sql_tool.py`
- [ ] Ines : `src/doc_tool.py`
- [ ] Ines : `src/web_tool.py`

## Méthode de travail

Chacune travaille sur sa branche, avec son propre compte GitHub,
puis ouvre une pull request que l'autre relit avant le merge.
