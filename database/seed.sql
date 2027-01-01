-- Donnees fictives, creees pour le projet.

INSERT INTO filieres (id, nom, capacite) VALUES
(1, 'Licence Informatique', 60),
(2, 'Licence Gestion', 80),
(3, 'Licence Anglais', 40),
(4, 'Licence Mathematiques', 50),
(5, 'Licence Physique', 45);

INSERT INTO etudiants (id, nom, niveau, credits_valides, filiere_id) VALUES
(1, 'Amine Trabelsi', 1, 60, 1),
(2, 'Sarra Gharbi', 1, 30, 1),
(3, 'Youssef Jlassi', 2, 60, 1),
(4, 'Mariem Ayari', 1, 60, 2),
(5, 'Omar Chebbi', 2, 30, 2),
(6, 'Nour Hamdi', 3, 60, 2),
(7, 'Rania Mejri', 1, 60, 3),
(8, 'Karim Zouari', 2, 30, 3),
(9, 'Yassine Bouzid', 2, 60, 1),
(10, 'Salma Mansour', 3, 60, 1),
(11, 'Hamza Riahi', 1, 45, 1),
(12, 'Ghada Sassi', 1, 15, 1),
(13, 'Firas Dridi', 1, 60, 3),
(14, 'Imen Khelifi', 3, 60, 3),
(15, 'Oussama Brahmi', 1, 60, 4),
(16, 'Asma Ferjani', 2, 30, 4),
(17, 'Skander Mejdoub', 3, 60, 4),
(18, 'Wassim Hammami', 1, 60, 5),
(19, 'Dorra Ben Salah', 2, 60, 5),
(20, 'Malek Jaziri', 1, 30, 5);

INSERT INTO notes (etudiant_id, matiere, coefficient, note) VALUES
(1, 'Algorithmique', 3, 14), (1, 'Mathematiques', 2, 11), (1, 'Anglais', 1, 13),
(2, 'Algorithmique', 3, 8),  (2, 'Mathematiques', 2, 9),  (2, 'Anglais', 1, 12),
(3, 'Bases de donnees', 3, 16), (3, 'Reseaux', 2, 13), (3, 'Anglais', 1, 15),
(4, 'Comptabilite', 3, 12), (4, 'Economie', 2, 10), (4, 'Anglais', 1, 9),
(5, 'Marketing', 3, 7), (5, 'Statistiques', 2, 11), (5, 'Anglais', 1, 10),
(6, 'Finance', 3, 15), (6, 'Droit', 2, 14), (6, 'Anglais', 1, 16),
(7, 'Grammaire', 3, 13), (7, 'Litterature', 2, 12), (7, 'Civilisation', 1, 10),
(8, 'Linguistique', 3, 9), (8, 'Traduction', 2, 10), (8, 'Civilisation', 1, 8),
(9, 'Bases de donnees', 3, 12), (9, 'Reseaux', 2, 14), (9, 'Anglais', 1, 11),
(10, 'Genie logiciel', 3, 13), (10, 'Intelligence artificielle', 2, 15), (10, 'Anglais', 1, 14),
(11, 'Algorithmique', 3, 11), (11, 'Mathematiques', 2, 6), (11, 'Anglais', 1, 12),
(12, 'Algorithmique', 3, 6), (12, 'Mathematiques', 2, 8), (12, 'Anglais', 1, 11),
(13, 'Grammaire', 3, 10), (13, 'Litterature', 2, 11), (13, 'Civilisation', 1, 14),
(14, 'Linguistique', 3, 15), (14, 'Traduction', 2, 16), (14, 'Civilisation', 1, 13),
(15, 'Analyse', 3, 16), (15, 'Algebre', 2, 17), (15, 'Anglais', 1, 12),
(16, 'Probabilites', 3, 9), (16, 'Analyse numerique', 2, 8), (16, 'Anglais', 1, 13),
(17, 'Topologie', 3, 11), (17, 'Optimisation', 2, 12), (17, 'Anglais', 1, 10),
(18, 'Mecanique', 3, 10), (18, 'Electricite', 2, 9), (18, 'Anglais', 1, 14),
(19, 'Optique', 3, 14), (19, 'Thermodynamique', 2, 13), (19, 'Anglais', 1, 15),
(20, 'Mecanique', 3, 7), (20, 'Electricite', 2, 9), (20, 'Anglais', 1, 10);
