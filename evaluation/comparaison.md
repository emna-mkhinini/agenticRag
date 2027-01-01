# RAG classique et agent : comparaison

Modèle : openai/gpt-oss-120b. Le temps ne compte pas l'attente due au quota gratuit de Groq.

## Questions sur les documents

Moyennes sur 5 questions : D1, D2, D3, D4, D5.

| Mesure | RAG classique | Agent |
|---|---:|---:|
| Temps moyen (s) | 0,59 | 1,06 |
| Appels au LLM | 1 | 3 |
| Tokens (entrée + sortie) | 2 626 | 4 295 |

![Questions sur les documents](comparaison_documents.png)

## Questions qui demandent SQL ou le Web

Moyennes sur 5 questions : M1, M2, M3, M4, M5.

| Mesure | RAG classique | Agent |
|---|---:|---:|
| Temps moyen (s) | 0,38 | 4,64 |
| Appels au LLM | 1 | 5 |
| Tokens (entrée + sortie) | 2 614 | 5 570 |

![Questions qui demandent SQL ou le Web](comparaison_toutes.png)
