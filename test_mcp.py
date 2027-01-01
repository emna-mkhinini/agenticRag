# Test du serveur MCP, sans Groq : python test_mcp.py
# Ce programme joue le role de l'application qui utilise les outils.
import asyncio
import sys
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

SERVEUR = Path(__file__).resolve().parent / "serveur_mcp.py"


async def main():
    parametres = StdioServerParameters(
        command=sys.executable, args=[str(SERVEUR)]
    )

    async with stdio_client(parametres) as (lecture, ecriture):
        async with ClientSession(lecture, ecriture) as session:
            await session.initialize()

            # 1. Les outils sont visibles
            outils = (await session.list_tools()).tools
            noms = [outil.name for outil in outils]
            assert noms == ["structure_base", "interroger_base"]
            print("OK : outils visibles :", ", ".join(noms))

            # 2. Lecture de la base
            resultat = await session.call_tool("interroger_base", {
                "requete": "SELECT COUNT(*) AS nombre FROM etudiants"
            })
            assert "'nombre': 20" in resultat.content[0].text
            print("OK : base lue :", resultat.content[0].text)

            # 3. Ecriture refusee
            resultat = await session.call_tool("interroger_base", {
                "requete": "DELETE FROM notes"
            })
            assert resultat.isError
            print("OK : ecriture refusee")

    print("\nTous les tests sont reussis.")


if __name__ == "__main__":
    asyncio.run(main())
