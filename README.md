# UniGuide : assistant Agentic RAG multi-sources

UniGuide répond aux questions sur les études universitaires en Tunisie.
Un agent choisit lui-même où chercher : dans des documents officiels (PDF),
dans une base de données SQL ou sur le Web. Il peut combiner plusieurs
sources pour une seule question.

Ce projet fait évoluer notre RAG classique vers un système agentique.

## Exemples de questions

| Question | Source utilisée |
|---|---|
| Combien de crédits faut-il pour passer en deuxième année ? | Documents |
| Combien d'étudiants y a-t-il en Licence Gestion ? | SQL |
| Quel est le site officiel de l'orientation universitaire ? | Web |
| Est-ce que Sarra Gharbi peut passer en deuxième année ? | SQL et documents |
| Comment Sarra Gharbi peut-elle atteindre la moyenne ? | Agent conseiller |

Les étudiants et leurs notes sont fictifs.

## Architecture

Nous avons choisi l'architecture 1 : un agent principal avec trois outils.
Un agent supplémentaire, le conseiller, est appelé comme un outil.

```mermaid
flowchart TD
    Q[Question] --> G{Guardrails}
    G -- refusée --> T[Trace]
    G -- acceptée --> A[Agent principal]
    A <--> S[(SQL)]
    A <--> D[Documents PDF]
    A <--> W[Web]
    A <--> C[Agent conseiller]
    A --> R{Reflection}
    R -- à corriger --> A
    R -- correcte --> T
    T --> F[Réponse]
```

| Élément | Rôle | Fichier |
|---|---|---|
| Agent principal | Choisit les outils et rédige la réponse (LangGraph) | `src/agent.py` |
| Outil SQL | Transforme la question en requête SQL, en lecture seule | `src/sql_tool.py` |
| Outil documents | Recherche hybride FAISS et BM25 du RAG classique | `src/doc_tool.py` |
| Outil Web | Recherche avec DuckDuckGo et donne les liens | `src/web_tool.py` |
| Agent conseiller | Calcule les notes à obtenir et donne des conseils | `src/conseiller.py` |
| Reflection | Compare la réponse aux résultats et demande une correction | `src/reflection.py` |
| Guardrails | Refuse les questions vides, trop longues ou dangereuses | `src/guardrails.py` |
| Traces | Enregistre les actions, les résultats et la durée | `src/traces.py` |

L'agent garde les trois dernières questions de la conversation en mémoire.
Il est limité à 4 tours de recherche et à 1 correction par question.

## Installation

Il faut Python 3.12 ou plus et une clé API Groq gratuite
([console.groq.com/keys](https://console.groq.com/keys)).

```powershell
git clone https://github.com/emna-mkhinini/agenticRag.git
cd agenticRag
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Ouvrir ensuite `.env` et remplacer `your_api_key_here` par la clé.

La base de données et l'index des documents sont déjà dans le dépôt.
Pour les recréer :

```powershell
.\venv\Scripts\python.exe creer_base.py
.\venv\Scripts\python.exe -X utf8 main.py
```

## Utilisation

```powershell
.\venv\Scripts\python.exe -m streamlit run app.py
```

L'interface s'ouvre sur http://localhost:8501. Sous chaque réponse,
« Étapes de l'agent » montre les recherches et leurs résultats.

L'ancien RAG classique est toujours disponible :

```powershell
.\venv\Scripts\python.exe -m streamlit run app_classique.py
```

## Base de données

La base SQLite contient trois tables reliées par des clés étrangères :

```text
filieres (5) --< etudiants (20) --< notes (60)
```

Scripts : `database/schema.sql` (création) et `database/seed.sql`
(données).

## Tests

Tests rapides, sans clé Groq :

```powershell
.\venv\Scripts\python.exe test_sql.py
.\venv\Scripts\python.exe test_agent.py
.\venv\Scripts\python.exe test_reflection.py
.\venv\Scripts\python.exe test_memoire.py
.\venv\Scripts\python.exe test_guardrails.py
.\venv\Scripts\python.exe test_conseiller.py
.\venv\Scripts\python.exe test_mcp.py
```

Tests fonctionnels avec le vrai LLM :

```powershell
.\venv\Scripts\python.exe -X utf8 tests_fonctionnels.py
```

Les résultats sont dans
[evaluation/tests_fonctionnels.md](evaluation/tests_fonctionnels.md).

## Comparaison avec le RAG classique

Les deux systèmes répondent aux mêmes questions
([evaluation/questions.json](evaluation/questions.json)), avec le même modèle.

```powershell
.\venv\Scripts\python.exe -X utf8 comparaison.py
.\venv\Scripts\python.exe -X utf8 graphiques.py
```

La première commande mesure le temps, les tokens et les appels au LLM.
La deuxième crée les tableaux et les graphiques dans `evaluation/`.

## Serveur MCP

`serveur_mcp.py` permet à une autre application de lire la base de données.
Il donne deux outils : `structure_base` et `interroger_base`
(requêtes SELECT seulement).

Exemple de configuration pour Claude Desktop, avec le chemin du projet :

```json
{
  "mcpServers": {
    "uniguide": {
      "command": "C:\\chemin\\agenticRag\\venv\\Scripts\\python.exe",
      "args": ["C:\\chemin\\agenticRag\\serveur_mcp.py"]
    }
  }
}
```

## Limites

- Le quota gratuit de Groq limite le nombre de questions par jour et peut
  ralentir les réponses.
- L'agent fait plusieurs appels au LLM par question : il est plus lent et
  plus coûteux que le RAG classique.
- La reflection réduit les erreurs, mais ne les supprime pas toutes.
- La mémoire est effacée quand l'application s'arrête.

## Réalisé par

- Emna Mkhinini
- Ines Hmila

La répartition du travail est dans [REPARTITION.md](REPARTITION.md).

École Polytechnique de Sousse, 5ème année Génie Informatique DS.
Module Prompt Engineering & Agentic IA, année universitaire 2026-2027.
