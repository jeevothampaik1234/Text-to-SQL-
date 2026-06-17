INSERT INTO members (id, name, city) VALUES
(1, 'Anika Roy', 'Kolkata'),
(2, 'Dev Malhotra', 'Delhi'),
(3, 'Isha Verma', 'Pune');

INSERT INTO authors (id, name, country) VALUES
(11, 'Ruskin Bond', 'India'),
(12, 'Paulo Coelho', 'Brazil'),
(13, 'Agatha Christie', 'United Kingdom');

INSERT INTO books (id, title, author_id, genre) VALUES
(21, 'The Blue Umbrella', 11, 'Fiction'),
(22, 'The Alchemist', 12, 'Philosophical Fiction'),
(23, 'Murder on the Orient Express', 13, 'Mystery');

INSERT INTO loans (id, member_id, book_id, loan_date, return_date) VALUES
(31, 1, 21, '2026-04-03', '2026-04-10'),
(32, 2, 22, '2026-04-05', NULL),
(33, 3, 23, '2026-04-06', NULL),
(34, 1, 22, '2026-04-11', NULL);
