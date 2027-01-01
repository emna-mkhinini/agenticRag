-- Une filiere contient plusieurs etudiants.
-- Un etudiant a plusieurs notes.

DROP TABLE IF EXISTS notes;
DROP TABLE IF EXISTS etudiants;
DROP TABLE IF EXISTS filieres;

CREATE TABLE filieres (
    id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL UNIQUE,
    capacite INTEGER NOT NULL
);

CREATE TABLE etudiants (
    id INTEGER PRIMARY KEY,
    nom TEXT NOT NULL,
    niveau INTEGER NOT NULL CHECK (niveau BETWEEN 1 AND 3),
    -- credits obtenus cette annee, sur 60
    credits_valides INTEGER NOT NULL CHECK (credits_valides BETWEEN 0 AND 60),
    filiere_id INTEGER NOT NULL,
    FOREIGN KEY (filiere_id) REFERENCES filieres(id)
);

CREATE TABLE notes (
    id INTEGER PRIMARY KEY,
    etudiant_id INTEGER NOT NULL,
    matiere TEXT NOT NULL,
    coefficient INTEGER NOT NULL CHECK (coefficient > 0),
    note REAL NOT NULL CHECK (note BETWEEN 0 AND 20),
    FOREIGN KEY (etudiant_id) REFERENCES etudiants(id)
);
