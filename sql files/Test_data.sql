-- SCHEMA: Student Performance & Learning Analytics - Ive created this so that anyone can try it out on their system.

-- Drop existing tables (for clean re-run)
DROP TABLE IF EXISTS weekly_logs, attendance, grades, courses, instructors, students CASCADE;

-- TABLE: students
CREATE TABLE students (
    student_id VARCHAR PRIMARY KEY,
    name VARCHAR,
    gender VARCHAR,
    race_ethnicity VARCHAR,
    parental_education VARCHAR,
    lunch VARCHAR,
    test_preparation VARCHAR
);

-- TABLE: instructors
CREATE TABLE instructors (
    instructor_id VARCHAR PRIMARY KEY,
    name VARCHAR,
    department VARCHAR
);

-- TABLE: courses
CREATE TABLE courses (
    course_id VARCHAR PRIMARY KEY,
    name VARCHAR,
    instructor_id VARCHAR REFERENCES instructors(instructor_id)
);

-- TABLE: grades
CREATE TABLE grades (
    grade_id VARCHAR PRIMARY KEY,
    student_id VARCHAR REFERENCES students(student_id),
    course_id VARCHAR REFERENCES courses(course_id),
    exam_score INT,
    predicted_score INT
);

-- TABLE: attendance
CREATE TABLE attendance (
    attendance_id VARCHAR PRIMARY KEY,
    student_id VARCHAR REFERENCES students(student_id),
    course_id VARCHAR REFERENCES courses(course_id),
    date DATE,
    present BOOLEAN
);

-- TABLE: weekly_logs
CREATE TABLE weekly_logs (
    student_id VARCHAR REFERENCES students(student_id),
    week_start DATE,
    reading_done BOOLEAN,
    spelling_done BOOLEAN,
    tables_done BOOLEAN,
    mood VARCHAR,
    meeting_required BOOLEAN,
    last_updated TIMESTAMP,
    PRIMARY KEY (student_id, week_start)
);

-- SAMPLE DATA: students
INSERT INTO students VALUES 
('S001', 'Alice Smith', 'Female', 'Group A', 'Bachelor's', 'Standard', 'Completed'),
('S002', 'Ben Jones', 'Male', 'Group B', 'High School', 'Free/Reduced', 'None');

-- SAMPLE DATA: instructors
INSERT INTO instructors VALUES 
('I001', 'Ms. Taylor', 'Math'),
('I002', 'Mr. Green', 'English');

-- SAMPLE DATA: courses
INSERT INTO courses VALUES 
('C001', 'Mathematics', 'I001'),
('C002', 'Reading & Writing', 'I002');

-- SAMPLE DATA: grades
INSERT INTO grades VALUES 
('G001', 'S001', 'C001', 85, 88),
('G002', 'S001', 'C002', 78, 80),
('G003', 'S002', 'C001', 60, 70);

-- SAMPLE DATA: attendance
INSERT INTO attendance VALUES 
('A001', 'S001', 'C001', '2025-06-03', TRUE),
('A002', 'S002', 'C001', '2025-06-03', FALSE);

-- SAMPLE DATA: weekly_logs
INSERT INTO weekly_logs VALUES 
('S001', '2025-06-03', TRUE, TRUE, TRUE, '😊', FALSE, NOW()),
('S002', '2025-06-03', TRUE, FALSE, TRUE, '😟', TRUE, NOW());
