# Student Wellbeing Tracker

A PostgreSQL database and two Streamlit dashboards for tracking primary school pupils' academic performance, attendance and wellbeing, so that teachers and parents can spot children who may need extra support early.

<p align="center"><img src="Graphs/predicted_vs_actual_scores.png" alt="Predicted vs actual exam scores" width="600"></p>
<p align="center"><em>Predicted vs actual exam scores. Pupils far below the line scored much lower than expected, and the dashboard flags them for support.</em></p>

## Why this project matters

Teachers are often too stretched to notice the less obvious signs that a child is struggling, whether that is emotional distress, problems at home or an undiagnosed learning difficulty. In most schools the information that could reveal those signs (attendance, test scores, support needs) is scattered across separate spreadsheets, which delays support. This project brings it together in one database focused on 7–9-year-olds, with dashboards that flag at-risk and underperforming pupils for teachers and give parents a simple view of their child's progress, so problems can be picked up earlier.

## What it does

**Teacher / administrator dashboard (`app.py`)**
- Overview of scores and the impact of the test preparation programme
- Individual student scores and attendance trends
- At-risk and underperforming students (predicted vs actual scores), with downloadable lists
- Instructor performance summaries
- Weekly learning logs

**Student / parent portal (`app_student_parent.py`)**
- Login with a student ID and password
- View the child's grades and attendance, and download their data

## Tools used

- **PostgreSQL** (managed with pgAdmin 4): relational schema, indexes, views and stored procedures
- **Python**: pandas, NumPy, SQLAlchemy, psycopg2
- **Streamlit**: interactive dashboards
- **Matplotlib / Seaborn**: charts

## Data

The base data is the public **Students Performance in Exams** dataset from Kaggle (fictional exam scores for 1,000 students):
https://www.kaggle.com/datasets/spscientist/students-performance-in-exams

From it I generated synthetic supporting tables (student IDs, courses, instructors, grades with predicted scores, and daily attendance). All data is fictional; there are no real pupils in it. The CSV files are in `data/`:

| File | Contents | Created by |
|---|---|---|
| `StudentsPerformance.csv` | Original Kaggle dataset | Kaggle |
| `student.csv`, `courses.csv`, `instructors.csv` | Students, courses and instructors | Generated |
| `grades.csv` | Exam and predicted scores | `grade data.py`, `PredictedGrade.py` |
| `attendance.csv` | Daily attendance records | `attendance.py` |

## Project structure

```
app.py                  Teacher / administrator dashboard
app_student_parent.py   Student / parent portal
config.py               Database connection (reads settings from .env)
query.py                Analytical SQL queries
visualisations.py       Runs the queries and saves charts to Graphs/
grade data.py           Builds grades.csv from the Kaggle data
PredictedGrade.py       Adds predicted scores to the grades
attendance.py           Generates attendance records
sql files/              Database schema, sample data and optimisations (indexes, views, stored procedures)
data/                   CSV data files
Queries/                Saved query results
Graphs/                 Saved charts
```

## How to run it

1. **Install the dependencies** (Python 3):
   ```
   python -m venv venv
   venv\Scripts\activate          # Windows
   source venv/bin/activate       # Mac/Linux
   pip install -r requirements.txt
   ```
2. **Create the database.** In PostgreSQL, create a database called `student_performance`, then run `sql files/Test_data.sql` (creates the tables with sample data) and `sql files/optimizations.sql`. To use the full dataset, import the CSV files in `data/` into the matching tables, for example with pgAdmin's import tool.
3. **Add your settings.** Copy `.env.example` to `.env` and fill in your database password and a password for the student/parent login. The `.env` file is private and is never uploaded.
4. **Run a dashboard:**
   ```
   streamlit run app.py
   streamlit run app_student_parent.py
   ```
