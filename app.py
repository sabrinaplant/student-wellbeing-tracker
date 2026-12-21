import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np


# DATABASE CONNECTION 
from config import engine

# STREAMLIT SETUP
st.set_page_config(page_title="Student Analytics Dashboard", layout="wide")
st.title("Student Performance & Learning Analytics")
st.markdown("---")



# SIDEBAR NAVIGATION 
option = st.sidebar.radio("Navigation", [
    "Overview",
    "Student Scores",
    "Attendance Trends",
    "At-Risk Students",
    "Underperforming Students",
    "Instructor Dashboard",
    "Teacher View: Learning Logs"
])



# OVERVIEW TAB 
if option == "Overview":
    st.subheader("Project Overview")
    st.markdown("""
    This interactive dashboard provides insights into student performance across different dimensions, including:
    
    - Test preparation programs
    - Attendance behavior
    - Instructor effectiveness
    - Student risk factors

    The data is collected and managed through a normalized PostgreSQL database. This app allows school administrators and educators to explore trends, identify at-risk students, and evaluate academic strategies using real-time data.
    """)

    st.markdown("---")
    st.markdown("### Track Individual Student Progress")

    student_ids = pd.read_sql("SELECT DISTINCT student_id FROM students", engine)["student_id"].tolist()
    selected_id = st.selectbox("Select a student ID", student_ids)

    student_info = pd.read_sql(f"SELECT * FROM students WHERE student_id = '{selected_id}'", engine)
    grades = pd.read_sql(f"""
        SELECT c.name AS course, g.exam_score
        FROM grades g
        JOIN courses c ON g.course_id = c.course_id
        WHERE g.student_id = '{selected_id}';
    """, engine)
    attendance = pd.read_sql(f"""
        SELECT COUNT(*) FILTER (WHERE present) * 1.0 / COUNT(*) AS attendance_rate
        FROM attendance
        WHERE student_id = '{selected_id}';
    """, engine)

    st.markdown("#### Profile")
    st.dataframe(student_info)
    st.markdown("#### Course Grades")
    st.dataframe(grades)
    st.markdown("#### Attendance Rate")
    st.metric("Attendance Rate", f"{round(attendance.iloc[0,0]*100, 1)}%")

# STUDENT SCORES TAB
elif option == "Student Scores":
    df = pd.read_sql("""
        SELECT test_preparation, ROUND(AVG(g.exam_score), 1) AS avg_score, COUNT(*) AS student_count
        FROM students s
        JOIN grades g ON s.student_id = g.student_id
        GROUP BY test_preparation
        ORDER BY avg_score DESC;
    """, engine)

    st.subheader("Test Preparation Program Impact")
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Average Score by Group")
        fig, ax = plt.subplots()
        sns.barplot(data=df, x="test_preparation", y="avg_score", ax=ax, palette="Set2")
        ax.set_ylabel("Average Score")
        st.pyplot(fig)

    with col2:
        st.markdown("#### Student Participation")
        fig2, ax2 = plt.subplots()
        ax2.pie(df["student_count"], labels=df["test_preparation"], autopct="%1.1f%%", startangle=90)
        st.pyplot(fig2)

   

    # Radar Chart for Selected Student
    st.markdown("### Radar Chart for Individual Student")
    student_ids = pd.read_sql("SELECT DISTINCT student_id FROM students", engine)["student_id"].tolist()
    selected_student = st.selectbox("Select a student for radar chart", student_ids)

    radar_data = pd.read_sql(f"""
        SELECT c.name AS course, g.exam_score
        FROM grades g
        JOIN courses c ON g.course_id = c.course_id
        WHERE g.student_id = '{selected_student}';
    """, engine)

    if not radar_data.empty:
        categories = radar_data['course'].tolist()
        values = radar_data['exam_score'].tolist()

        # Close the loop by repeating the first value
        values += values[:1]
        
        # Angles equally spaced around the circle
        angles = np.linspace(0, 2 * np.pi, len(categories), endpoint=False).tolist()
        angles += angles[:1]

        fig3, ax3 = plt.subplots(figsize=(5, 5), subplot_kw=dict(polar=True))
        ax3.plot(angles, values, linewidth=2, linestyle='solid')
        ax3.fill(angles, values, alpha=0.25)

        # Set the angle labels
        ax3.set_xticks(angles[:-1])
        ax3.set_xticklabels(categories)

        # Adding numerical labels to the radial axis 
        ax3.set_yticks([20, 40, 60, 80, 100])
        ax3.set_yticklabels(["20", "40", "60", "80", "100"])

        
        ax3.set_title(f"Performance Profile: {selected_student}")
        ax3.grid(True)
        


        st.pyplot(fig3)
    else:
        st.warning("This student has no exam scores.")

# ATTENDANCE TRENDS 
elif option == "Attendance Trends":
    st.subheader("Individual Attendance Overview")
    
    # Get a list of student IDs
    student_ids = pd.read_sql("SELECT DISTINCT student_id FROM attendance", engine)["student_id"].tolist()
    selected_student = st.selectbox("Select a student", student_ids)
    
    # Fetch attendance data for the selected student
    df = pd.read_sql(f"""
        SELECT COUNT(*) AS total_sessions,
               SUM(CASE WHEN present THEN 1 ELSE 0 END) AS sessions_attended,
               MIN(date) AS start_date,
               MAX(date) AS end_date
        FROM attendance
        WHERE student_id = '{selected_student}';
    """, engine)
    
    attended = int(df["sessions_attended"].iloc[0])
    total = int(df["total_sessions"].iloc[0])
    missed = total - attended
    start_date = pd.to_datetime(df["start_date"].iloc[0]).strftime("%d/%m/%Y")
    end_date = pd.to_datetime(df["end_date"].iloc[0]).strftime("%d/%m/%Y")
    
    # Creating pie chart
    fig, ax = plt.subplots(figsize=(1.5, 1.5))  
    ax.pie([attended, missed], labels=["Attended", "Missed"], autopct="%1.1f%%", colors=["#CF70EC", "#DF171A"])
    ax.set_title(f"Attendance Overview for {selected_student}")
    st.pyplot(fig, use_container_width=False)

    # summary text
    st.markdown(f"**{selected_student}** attended **{attended}** out of **{total}** sessions from **{start_date}** to **{end_date}**.")





# AT-RISK STUDENTS 
elif option == "At-Risk Students":
    st.subheader("Explore Underperformance Patterns")
    pattern = st.selectbox("Filter by pattern:", [
        "Low Scores + Low Attendance",
        "High Scores + Low Attendance"
    ])

    base_sql = """
        WITH att_rate AS (
            SELECT student_id,
                SUM(CASE WHEN present THEN 1 ELSE 0 END)::FLOAT / COUNT(*) AS attendance_rate
            FROM attendance GROUP BY student_id
        ),
        avg_scores AS (
            SELECT student_id, AVG(exam_score) AS avg_score
            FROM grades GROUP BY student_id
        )
        SELECT s.student_id, s.gender, ROUND(a.avg_score, 1) AS avg_score,
               ROUND(r.attendance_rate::NUMERIC, 2) AS attendance_rate
        FROM avg_scores a
        JOIN att_rate r ON a.student_id = r.student_id
        JOIN students s ON s.student_id = a.student_id
    """

    if pattern == "Low Scores + Low Attendance":
        sql = base_sql + " WHERE a.avg_score < 60 AND r.attendance_rate < 0.75"
    elif pattern == "Low Scores + High Attendance":
        sql = base_sql + " WHERE a.avg_score < 60 AND r.attendance_rate >= 0.75"
    else:
        sql = base_sql + " WHERE a.avg_score >= 70 AND r.attendance_rate < 0.6"

    df = pd.read_sql(sql, engine)
    st.dataframe(df)

    if not df.empty:
        st.download_button("Download At-Risk Student List", df.to_csv(index=False), "at_risk_students.csv")

    st.markdown("#### Potential Learning Difficulty Flags (High Effort, Low Outcome)")

    query = """
        WITH att_rate AS (
        SELECT student_id,
            SUM(CASE WHEN present THEN 1 ELSE 0 END)::FLOAT / COUNT(*) AS attendance_rate
        FROM attendance GROUP BY student_id
    ),
    avg_scores AS (
        SELECT student_id, AVG(exam_score) AS avg_score
        FROM grades
        GROUP BY student_id
    ),
    engagement AS (
        SELECT student_id, week_start,
            bool_and(reading_done) AND bool_and(spelling_done) AND bool_and(tables_done) AS all_tasks_done
        FROM weekly_logs
        GROUP BY student_id, week_start
    ),
    fully_engaged AS (
        SELECT s.student_id
        FROM students s
        JOIN engagement e ON s.student_id = e.student_id
        WHERE s.test_preparation = 'completed'
        AND e.all_tasks_done = TRUE
    )
    SELECT s.student_id, s.gender, ROUND(a.avg_score, 1) AS avg_score
    FROM avg_scores a
    JOIN fully_engaged f ON a.student_id = f.student_id
    JOIN students s ON s.student_id = a.student_id
    WHERE a.avg_score <= 50;

    """
    df = pd.read_sql(query, engine)

    if df.empty:
        st.success("No students found matching this criteria. Good news!")
    else:
        st.warning("These students may need additional support or assessment:")
        st.dataframe(df)

        st.download_button("Download Learning Difficulty Candidates", df.to_csv(index=False), "learning_difficulty_candidates.csv")


# INSTRUCTOR DASHBOARD 
elif option == "Instructor Dashboard":
    df = pd.read_sql("""
        SELECT i.name AS instructor, c.name AS course, ROUND(AVG(g.exam_score), 1) AS avg_score
        FROM grades g
        JOIN courses c ON g.course_id = c.course_id
        JOIN instructors i ON c.instructor_id = i.instructor_id
        GROUP BY i.name, c.name;
    """, engine)

    st.subheader("Instructor Performance")
    st.dataframe(df)

    fig, ax = plt.subplots(figsize=(10, 5))
    sns.barplot(data=df, x="instructor", y="avg_score", ax=ax, palette="muted")
    ax.set_title("Average Exam Scores by Instructor")
    plt.xticks(rotation=45)
    st.pyplot(fig, use_container_width=False)

elif option == "Teacher View: Learning Logs":
    st.subheader("Teacher Dashboard: Weekly Learning Logs")

    st.info("""
    This view is designed for **teachers** to monitor student engagement in key weekly learning activities:
    - ✅ Reading Practice
    - ✅ Spelling Practice
    - ✅ Times Tables Practice

    By reviewing this data, teachers can identify students who may need additional support or encouragement, spot patterns of engagement over time, and make informed decisions to enhance learning outcomes.
    """)

    logs = pd.read_sql("""
        SELECT wl.student_id, s.gender, wl.week_start, 
            wl.reading_done, wl.spelling_done, wl.tables_done,
            wl.mood, wl.meeting_required, wl.last_updated
        FROM weekly_logs wl
        JOIN students s ON wl.student_id = s.student_id
        ORDER BY wl.week_start DESC, wl.student_id;
    """, engine)


    if logs.empty:
        st.warning("No weekly logs found yet.")
    else:
        # Optional filter
        unique_weeks = logs['week_start'].drop_duplicates().sort_values(ascending=False).astype(str).tolist()
        selected_week = st.selectbox("Filter by Week", options=unique_weeks)
        filtered_logs = logs[logs['week_start'].astype(str) == selected_week]

        st.dataframe(filtered_logs)

        st.download_button("Download Learning Logs", filtered_logs.to_csv(index=False), "learning_logs.csv")
       
    # Show students who need a meeting
    meeting_alerts = logs[(logs['meeting_required'] == True)]

    if not meeting_alerts.empty:
        st.markdown("### ⚠️ Students Needing Teacher Follow-Up")
        st.warning("These students had a concerning mood reported by parents:")
        st.dataframe(meeting_alerts[["student_id", "gender", "week_start", "mood", "last_updated"]])
    else:
        st.success("✅ No meeting alerts this week. Great job!")
    

# UNDERPERFORMING STUDENTS 
elif option == "Underperforming Students":
    st.subheader("Underperforming Students (Predicted vs Actual)")

    # Query to get underperforming students
    df = pd.read_sql("""
        WITH att_rate AS (
            SELECT student_id,
                SUM(CASE WHEN present THEN 1 ELSE 0 END)::FLOAT / COUNT(*) AS attendance_rate
            FROM attendance GROUP BY student_id
        )
        SELECT s.student_id, s.gender, g.course_id, g.exam_score, g.predicted_score,
            (g.predicted_score - g.exam_score) AS performance_gap,
            ROUND((r.attendance_rate * 100)::NUMERIC, 1) AS attendance_rate
        FROM grades g
        JOIN students s ON g.student_id = s.student_id
        JOIN att_rate r ON g.student_id = r.student_id
        WHERE g.exam_score < g.predicted_score;
    """, engine)

    if df.empty:
        st.warning("No underperforming students found.")
    else:
        # Show table
        st.dataframe(df)

        # Pie chart: % of underperforming students
        st.markdown("#### Percentage of Underperforming Students")
        total_students = pd.read_sql("SELECT COUNT(DISTINCT student_id) AS total FROM students;", engine)["total"].iloc[0]
        underperforming_students = df["student_id"].nunique()
        normal_students = total_students - underperforming_students

        fig2, ax2 = plt.subplots(figsize=(1.5,1.5))
        ax2.pie([underperforming_students, normal_students], labels=["Underperforming", "Others"], autopct="%1.1f%%", colors=["#FF5252", "#CF70EC"])
        st.pyplot(fig2, use_container_width=False)

        # Critical intervention candidates: students with performance gap > 20
        st.markdown("#### Critical Intervention Candidates (Performance Gap > 20)")
        critical_df = df[df["performance_gap"] > 20]
        st.dataframe(critical_df)

        if not critical_df.empty:
            st.download_button("Download Critical List", critical_df.to_csv(index=False), "critical_intervention_students.csv")


# FOOTER 
st.markdown("""
    <hr>
    <p style="text-align:center; font-size: 14px; color: #777777;">
    © 2025 Student Performance & Learning Analytics Dashboard
    </p>
""", unsafe_allow_html=True)
