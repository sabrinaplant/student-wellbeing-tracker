import pandas as pd
import random
from datetime import datetime, timedelta

# Load student and course IDs
students_df = pd.read_csv("data/student.csv")
courses_df = pd.read_csv("data/courses.csv")

students = students_df['student_id'].tolist()
courses = courses_df['course_id'].tolist()

# Generating 10 weekday dates starting from Oct 1, 2024
start_date = datetime(2024, 10, 1)
dates = []
current_date = start_date

while len(dates) < 10:
    if current_date.weekday() < 5:  # 0 = Monday, 4 = Friday
        dates.append(current_date.strftime('%Y-%m-%d'))
    current_date += timedelta(days=1)


attendance_records = []
id_counter = 1

# Generating attendance
for student_id in students:
    for course_id in courses:
        for date in dates:
            attendance_records.append({
                'attendance_id': 'A' + str(id_counter).zfill(4),
                'student_id': student_id,
                'course_id': course_id,
                'date': date,
                'present': random.choice([True, False])
            })
            id_counter += 1

# Creating DataFrame 
attendance_df = pd.DataFrame(attendance_records)
attendance_df.to_csv('attendance.csv', index=False)
