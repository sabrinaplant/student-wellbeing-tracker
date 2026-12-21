from config import engine

import pandas as pd



#queries
queries = {
    "avg_score_by_gender_and_course": """
        SELECT s.gender, c.name AS course_name, ROUND(AVG(g.exam_score), 1) AS avg_score
        FROM grades g
        JOIN students s ON g.student_id = s.student_id
        JOIN courses c ON g.course_id = c.course_id
        GROUP BY s.gender, c.name
        ORDER BY c.name, s.gender;
    """,

    "most_difficult_course": """
        SELECT c.name AS course_name, ROUND(AVG(g.exam_score), 1) AS avg_score
        FROM grades g
        JOIN courses c ON g.course_id = c.course_id
        GROUP BY c.name
        ORDER BY avg_score ASC
        LIMIT 1;
    """,

   "test_prep_vs_grades": """
    SELECT s.test_preparation, ROUND(AVG(g.exam_score), 1) AS avg_score, COUNT(*) AS student_count
    FROM students s
    JOIN grades g ON s.student_id = g.student_id
    GROUP BY s.test_preparation
    ORDER BY avg_score DESC;
    """,


    "instructor_performance_summary": """
        SELECT i.name AS instructor_name, ROUND(AVG(g.exam_score), 1) AS avg_score
        FROM grades g
        JOIN courses c ON g.course_id = c.course_id
        JOIN instructors i ON c.instructor_id = i.instructor_id
        GROUP BY i.name
        ORDER BY avg_score DESC;
    """,

    "top_5_students": """
        SELECT s.student_id, s.gender, ROUND(AVG(g.exam_score), 1) AS avg_score
        FROM grades g
        JOIN students s ON g.student_id = s.student_id
        GROUP BY s.student_id
        ORDER BY avg_score DESC
        LIMIT 5;
    """,

    "math_score_distribution": """
        SELECT g.exam_score
        FROM grades g
        JOIN courses c ON g.course_id = c.course_id
        WHERE c.name = 'Mathematics';
    """,

    "predicted_vs_actual_scores": """
    SELECT student_id, course_id, predicted_score, exam_score
    FROM grades;
    """,


    "avg_score_by_parental_education": """
    SELECT s.parental_education, ROUND(AVG(g.exam_score), 1) AS avg_score, COUNT(*) AS student_count
    FROM students s
    JOIN grades g ON s.student_id = g.student_id
    GROUP BY s.parental_education
    ORDER BY avg_score DESC;
"""


}

# displaying each query
for name, sql in queries.items():
    print(f"\n--- {name.replace('_', ' ').title()} ---")
    query_string = str(sql).strip()  # Convert and clean string
    with engine.connect() as conn:
        df = pd.read_sql_query(query_string, con=conn)
    print(df)
    df.to_csv(f"{name}.csv", index=False)

