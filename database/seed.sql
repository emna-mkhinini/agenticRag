-- Donnees fictives, creees pour le projet.

INSERT INTO filieres (id, nom, capacite) VALUES
(1, 'Licence Informatique', 60),
(2, 'Licence Gestion', 80),
(3, 'Licence Anglais', 40);

INSERT INTO etudiants (id, nom, niveau, credits_valides, filiere_id) VALUES
(1, 'Amine Trabelsi', 1, 60, 1),
(2, 'Sarra Gharbi', 1, 30, 1),
(3, 'Youssef Jlassi', 2, 60, 1),
(4, 'Mariem Ayari', 1, 60, 2),
(5, 'Omar Chebbi', 2, 30, 2),
(6, 'Nour Hamdi', 3, 60, 2),
(7, 'Rania Mejri', 1, 60, 3),
(8, 'Karim Zouari', 2, 30, 3);

INSERT INTO notes (etudiant_id, matiere, coefficient, note) VALUES
(1, 'Algorithmique', 3, 14), (1, 'Mathematiques', 2, 11), (1, 'Anglais', 1, 13),
(2, 'Algorithmique', 3, 8),  (2, 'Mathematiques', 2, 9),  (2, 'Anglais', 1, 12),
(3, 'Bases de donnees', 3, 16), (3, 'Reseaux', 2, 13), (3, 'Anglais', 1, 15),
(4, 'Comptabilite', 3, 12), (4, 'Economie', 2, 10), (4, 'Anglais', 1, 9),
(5, 'Marketing', 3, 7), (5, 'Statistiques', 2, 11), (5, 'Anglais', 1, 10),
(6, 'Finance', 3, 15), (6, 'Droit', 2, 14), (6, 'Anglais', 1, 16),
(7, 'Grammaire', 3, 13), (7, 'Litterature', 2, 12), (7, 'Civilisation', 1, 10),
(8, 'Linguistique', 3, 9), (8, 'Traduction', 2, 10), (8, 'Civilisation', 1, 8);
