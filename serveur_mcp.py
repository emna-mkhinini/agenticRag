# Serveur MCP : une autre application (Claude Desktop, VS Code...)
# peut lire la base des etudiants d'UniGuide.
#
# L'application lance elle-meme : python serveur_mcp.py
from mcp.server.fastmcp import FastMCP

from src.sql_tool import executer_sql, lire_schema

serveur = FastMCP("UniGuide")


@serveur.tool()
def structure_base() -> str:
    """Donne les tables de la base des etudiants (donnees fictives).
    A appeler avant interroger_base."""

    return lire_schema()


@serveur.tool()
def interroger_base(requete: str) -> str:
    """Execute une requete SQLite SELECT, en lecture seule,
    sur la base des etudiants. Retourne 30 lignes au maximum."""

    lignes = executer_sql(requete.strip())

    return "\n".join(str(ligne) for ligne in lignes) or "Aucun resultat."


if __name__ == "__main__":
    serveur.run()
