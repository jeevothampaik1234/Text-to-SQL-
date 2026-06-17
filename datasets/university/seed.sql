INSERT INTO students (id, name, department, year_level) VALUES
(1, 'Neha Kapoor', 'Computer Science', 2),
(2, 'Vikram Rao', 'Mathematics', 3),
(3, 'Sara Khan', 'Computer Science', 1);

INSERT INTO instructors (id, name, department) VALUES
(11, 'Dr. Sen', 'Computer Science'),
(12, 'Dr. Iyer', 'Mathematics');

INSERT INTO courses (id, title, department, instructor_id) VALUES
(21, 'Database Systems', 'Computer Science', 11),
(22, 'Linear Algebra', 'Mathematics', 12),
(23, 'Python Programming', 'Computer Science', 11);

INSERT INTO enrollments (id, student_id, course_id, semester, grade) VALUES
(31, 1, 21, 'Spring 2026', 'A'),
(32, 1, 23, 'Spring 2026', 'A-'),
(33, 2, 22, 'Spring 2026', 'B+'),
(34, 3, 23, 'Spring 2026', 'A'),
(35, 3, 21, 'Spring 2026', 'B');
