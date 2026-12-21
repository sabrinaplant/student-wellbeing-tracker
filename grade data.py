import pandas as pd

# Load the original Kaggle data 
df = pd.read_csv("data/StudentsPerformance.csv")

# Reuse student IDs from student.csv 
student_ids = ['S' + str(i).zfill(3) for i in range(1, len(df) + 1)]
df['student_id'] = student_ids

# Map each subject to a course_id
subject_course_map = {
    'math score': 'C001',
    'reading score': 'C002',
    'writing score': 'C003'
}

# Build a list of grade records
grade_records = []

for i, row in df.iterrows():
    student_id = row['student_id']
    for subject, course_id in subject_course_map.items():
        grade_records.append({
            'student_id': student_id,
            'course_id': course_id,
            'exam_score': row[subject]
        })

# Convert to DataFrame
grades_df = pd.DataFrame(grade_records)

# Add grade_id
grades_df['grade_id'] = ['G' + str(i).zfill(3) for i in range(1, len(grades_df) + 1)]

# Reorder columns
grades_df = grades_df[['grade_id', 'student_id', 'course_id', 'exam_score']]

# Save to CSV
grades_df.to_csv("grades.csv", index=False)
