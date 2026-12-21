
-- STORED PROCEDURE: insert_grade

CREATE OR REPLACE FUNCTION insert_grade(
    p_grade_id VARCHAR,
    p_student_id VARCHAR,
    p_course_id VARCHAR,
    p_score INT
)
RETURNS VOID AS $$
BEGIN
    INSERT INTO grades (grade_id, student_id, course_id, exam_score)
    VALUES (p_grade_id, p_student_id, p_course_id, p_score);
END;
$$ LANGUAGE plpgsql;

-- VIEW: student_performance_summary

CREATE OR REPLACE VIEW student_performance_summary AS
SELECT
    s.student_id,
    s.gender,
    s.race_ethnicity,
    s.parental_education,
    g.course_id,
    c.name AS course_name,
    g.exam_score,
    a.date,
    a.present
FROM students s
JOIN grades g ON s.student_id = g.student_id
JOIN courses c ON g.course_id = c.course_id
JOIN attendance a ON s.student_id = a.student_id AND c.course_id = a.course_id;


-- INDEXES


-- Optimizing lookup for grade records by student and course
CREATE INDEX IF NOT EXISTS idx_grades_student_course
ON grades (student_id, course_id);

-- Optimizing attendance queries by student and date
CREATE INDEX IF NOT EXISTS idx_attendance_student_date
ON attendance (student_id, date);

-- Optimizing instructor-course relationships
CREATE INDEX IF NOT EXISTS idx_courses_instructor
ON courses (instructor_id);
