SELECT s.name, c.title, e.grade
FROM students s
JOIN enrollments e ON s.id = e.student_id
JOIN courses c ON e.course_id = c.id;

SELECT c.title, i.name AS instructor_name
FROM courses c
JOIN instructors i ON c.instructor_id = i.id;

SELECT s.name, c.title, i.name AS instructor_name
FROM students s
JOIN enrollments e ON s.id = e.student_id
JOIN courses c ON e.course_id = c.id
JOIN instructors i ON c.instructor_id = i.id;
