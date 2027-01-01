import sqlite3
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent / "database"
BASE = DOSSIER / "uniguide.db"


def creer_base():
    connexion = sqlite3.connect(BASE)

    # SQLite ne verifie les cles etrangeres que si on l'active
    connexion.execute("PRAGMA foreign_keys = ON")

    for fichier in ["schema.sql", "seed.sql"]:
        script = (DOSSIER / fichier).read_text(encoding="utf-8")
        connexion.executescript(script)

    connexion.commit()

    for table in ["filieres", "etudiants", "notes"]:
        nombre = connexion.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        print(table, ":", nombre, "lignes")

    connexion.close()


if __name__ == "__main__":
    creer_base()
