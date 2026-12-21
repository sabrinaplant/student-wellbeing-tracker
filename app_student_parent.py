import os
import streamlit as st
import pandas as pd
from sqlalchemy import text
import matplotlib.pyplot as plt
import seaborn as sns
import datetime

# DATABASE CONNECTION
from config import engine

# STREAMLIT SETUP
st.set_page_config(page_title="Student Analytics Dashboard", layout="wide")

# CUSTOM STYLING
st.markdown("""
    <style>
    html, body, [class*="css"]  {
        font-family: 'Segoe UI', sans-serif;
        background-color: #F5F7FA;
        color: #333333;
    }
    </style>
""", unsafe_allow_html=True)

# AUTH SYSTEM
universal_password = os.getenv("APP_PASSWORD")  # set in your .env file
student_ids = pd.read_sql("SELECT DISTINCT student_id FROM students", engine)["student_id"].tolist()

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    st.title("Student / Parent Portal Login")
    username = st.text_input("Student ID")
    password = st.text_input("Password", type="password")

    if st.button("Login"):
        if username in student_ids and password == universal_password:
            st.session_state.authenticated = True
            st.session_state.username = username
            st.rerun()
        else:
            st.error("Invalid student ID or password")

else:
    selected_student = st.session_state.username
    today = datetime.date.today()
    monday = today - datetime.timedelta(days=today.weekday())

    st.title("Student / Parent Dashboard")
    st.markdown("---")
    st.markdown(f"### Welcome to your child's personalized dashboard, {selected_student}!")

    # Load student data
    student_info = pd.read_sql(f"SELECT * FROM students WHERE student_id = '{selected_student}'", engine)
    grades = pd.read_sql(f"""
        SELECT c.name AS course, g.exam_score, g.predicted_score
        FROM grades g
        JOIN courses c ON g.course_id = c.course_id
        WHERE g.student_id = '{selected_student}';
    """, engine)
    attendance = pd.read_sql(f"""
        SELECT COUNT(*) FILTER (WHERE present) * 1.0 / COUNT(*) AS attendance_rate
        FROM attendance
        WHERE student_id = '{selected_student}';
    """, engine)

    # Display Metrics
    col1, col2 = st.columns(2)
    col1.metric("Average Exam Score", f"{round(grades['exam_score'].mean(), 1)}")
    col2.metric("Attendance Rate", f"{round(attendance['attendance_rate'].iloc[0] * 100, 1)}%")

    # Weekly Learning Log with Mood Check-In
    st.markdown("### Weekly Learning Log & Mood Check-In")
    query = f"""
        SELECT reading_done, spelling_done, tables_done, mood, meeting_required
        FROM weekly_logs
        WHERE student_id = '{selected_student}' AND week_start = '{monday}';
    """
    existing_log = pd.read_sql(query, engine)

    if existing_log.empty:
        log = {"reading": False, "spelling": False, "tables": False, "mood": ""}
    else:
        log = {
            "reading": existing_log['reading_done'].iloc[0],
            "spelling": existing_log['spelling_done'].iloc[0],
            "tables": existing_log['tables_done'].iloc[0],
            "mood": existing_log['mood'].iloc[0]
        }

    # Mood dropdown
    mood_options = ["🙂 Happy", "😐 Okay", "😢 Sad", "😟 Worried"]
    log["mood"] = st.selectbox("How did your child feel this week?", mood_options,
                            index=mood_options.index(log["mood"]) if log["mood"] in mood_options else 0)

    # Checkboxes for weekly tasks
    log["reading"] = st.checkbox("Completed Reading Practice?", value=log["reading"])
    log["spelling"] = st.checkbox("Completed Spelling Practice?", value=log["spelling"])
    log["tables"] = st.checkbox("Completed Times Tables Practice?", value=log["tables"])

    # Flag if meeting is needed
    meeting_required = log["mood"] in ["😢 Sad", "😟 Worried"]

    # Save or update the log entry
    with engine.begin() as conn:
        conn.execute(text(f"""
            INSERT INTO weekly_logs (student_id, week_start, reading_done, spelling_done, tables_done, mood, meeting_required)
            VALUES ('{selected_student}', '{monday}', {log['reading']}, {log['spelling']}, {log['tables']}, '{log['mood']}', {meeting_required})
            ON CONFLICT (student_id, week_start)
            DO UPDATE SET 
                reading_done = {log['reading']},
                spelling_done = {log['spelling']},
                tables_done = {log['tables']},
                mood = '{log['mood']}',
                meeting_required = {meeting_required},
                last_updated = CURRENT_TIMESTAMP;
        """))

    # Feedback summary
    st.success("Your weekly log has been saved.")
    st.markdown(f"""
    ✅ **Reading:** {'Done' if log['reading'] else 'Not yet'}  
    ✅ **Spelling:** {'Done' if log['spelling'] else 'Not yet'}  
    ✅ **Times Tables:** {'Done' if log['tables'] else 'Not yet'}  
    🌈 **Mood:** {log['mood']}  
    *(Week of {monday.strftime('%d/%m/%Y')})*
    """)

    # Meeting alert
    if meeting_required:
        st.error("⚠️ Your child's mood this week indicates concern. A teacher meeting is recommended.")
        st.markdown("Please expect a follow-up from the school to arrange a check-in meeting.")



    # Exam Performance Chart
    st.markdown("### Exam Scores by Course")
    st.dataframe(grades)

    fig, ax = plt.subplots(figsize=(5,2))
    sns.barplot(data=grades, x="course", y="exam_score", color="#4A47A3")
    ax.set_ylim(0, 100)
    ax.set_ylabel("Score")
    ax.set_xlabel("Course")
    ax.grid(axis='y', linestyle='--', alpha=0.7)
    st.pyplot(fig, use_container_width=False)

    # Attendance Pie Chart
    st.markdown("---")
    st.markdown("### Attendance Overview")
    attended = int(attendance['attendance_rate'].iloc[0] * len(grades))
    missed = len(grades) - attended

    fig2, ax2 = plt.subplots(figsize=(2,2))
    ax2.pie([attended, missed], labels=["Attended", "Missed"], autopct="%1.1f%%", colors=["#4CAF50", "#FF5252"])
    st.pyplot(fig2, use_container_width=False)

    # Download Option
    st.markdown("---")
    st.download_button("Download Your Data", grades.to_csv(index=False), "my_performance.csv")

    # Logout
    st.markdown("### Logout")
    if st.button("Logout"):
        st.session_state.authenticated = False
        st.rerun()

# FOOTER
st.markdown("""
    <hr>
    <p style="text-align:center; font-size: 14px; color: #777777;">
    © 2024 Student Performance & Learning Analytics Dashboard
    </p>
""", unsafe_allow_html=True)
