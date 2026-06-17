SELECT m.name, b.title, l.loan_date
FROM members m
JOIN loans l ON m.id = l.member_id
JOIN books b ON l.book_id = b.id;

SELECT b.title, a.name AS author_name
FROM books b
JOIN authors a ON b.author_id = a.id;

SELECT m.name, b.title, a.name AS author_name
FROM members m
JOIN loans l ON m.id = l.member_id
JOIN books b ON l.book_id = b.id
JOIN authors a ON b.author_id = a.id;
