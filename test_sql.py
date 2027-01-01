# Tests de l'outil SQL, sans appeler Groq : python test_sql.py
import sqlite3

from src import sql_tool


def doit_echouer(requete):
    try:
        sql_tool.executer_sql(requete)
    except (sqlite3.Error, ValueError):
        return
    raise AssertionError(f"Requete acceptee : {requete}")


# Remplace le LLM par des reponses fixes
def simuler_llm(*reponses):
    suite = iter(reponses)
    sql_tool.generer_sql = lambda question, correction="": next(suite)


# 1. Jointure, filtre et agregation
lignes = sql_tool.executer_sql(
    "SELECT SUM(n.note * n.coefficient) * 1.0 / SUM(n.coefficient) AS moyenne "
    "FROM etudiants e JOIN notes n ON n.etudiant_id = e.id "
    "WHERE e.nom LIKE '%Sarra%'"
)
assert lignes == [{"moyenne": 9.0}]
print("OK : jointure et moyenne")

# 2. Ecriture interdite
doit_echouer("DELETE FROM notes")
doit_echouer("UPDATE notes SET note = 20")
doit_echouer("DROP TABLE notes")
doit_echouer("SELECT 1; DELETE FROM notes")
print("OK : ecriture refusee")

# 3. La connexion elle-meme est en lecture seule
connexion = sql_tool.ouvrir_base()
try:
    connexion.execute("DELETE FROM notes")
    raise AssertionError("La connexion permet l'ecriture")
except sqlite3.OperationalError:
    print("OK : connexion en lecture seule")
finally:
    connexion.close()

# 4. Une requete fausse est corrigee au deuxieme essai
simuler_llm("SELECT age FROM etudiants",
            "SELECT COUNT(*) AS nombre FROM etudiants")
assert "'nombre': 20" in sql_tool.rechercher_sql.invoke("Combien ?")
print("OK : correction apres erreur")

# 5. Deux erreurs : l'outil s'arrete proprement
simuler_llm("SELECT age FROM etudiants", "SELECT age FROM etudiants")
assert "Erreur" in sql_tool.rechercher_sql.invoke("Quel age ?")
print("OK : arret apres deux essais")

# 6. Information absente et resultat vide
simuler_llm("IMPOSSIBLE")
assert "ne contient pas" in sql_tool.rechercher_sql.invoke("Meteo ?")
simuler_llm("SELECT nom FROM etudiants WHERE nom LIKE '%Inconnu%'")
assert "Aucun resultat" in sql_tool.rechercher_sql.invoke("Inconnu ?")
print("OK : information absente")

print("\nTous les tests sont reussis.")
