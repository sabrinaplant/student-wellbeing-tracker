from config import engine
import pandas as pd

import matplotlib.pyplot as plt
import seaborn as sns
from query import queries

for name, sql in queries.items():
    print(f"\n--- {name.replace('_', ' ').title()} ---")
    query_string = str(sql).strip()
    with engine.connect() as conn:
        df = pd.read_sql_query(query_string, con=conn)
    print(df)
    df.to_csv(f"{name}.csv", index=False)

    # Visualize selected queries
    if name == "avg_score_by_gender_and_course":
        plt.figure(figsize=(10, 6))
        sns.barplot(data=df, x="course_name", y="avg_score", hue="gender")
        plt.title("Average Score by Gender and Course")
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(f"{name}.png")
        plt.close()

    elif name == "avg_score_by_parental_education":
        plt.figure(figsize=(8, 5))
        sns.barplot(data=df, x="parental_education", y="avg_score")
        plt.title("Average Score by Parental Education")
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(f"{name}.png")
        plt.close()

    elif name == "instructor_performance_summary":
        plt.figure(figsize=(8, 5))
        sns.barplot(data=df, x="instructor_name", y="avg_score")
        plt.title("Instructor Performance Summary")
        plt.xticks(rotation=45, ha='right')
        plt.tight_layout()
        plt.savefig(f"{name}.png")
        plt.close()

    elif name == "test_prep_vs_grades":
        fig, axs = plt.subplots(1, 2, figsize=(12, 6))

        # Pie chart: student count by test preparation
        axs[0].pie(df["student_count"], labels=df["test_preparation"],
                autopct='%1.1f%%', startangle=90, colors=sns.color_palette("pastel"))
        axs[0].set_title("Student Distribution by Test Preparation")

        # Bar chart: average exam score by test preparation
        sns.barplot(data=df, x="test_preparation", y="avg_score", ax=axs[1], palette="Set2")
        axs[1].set_title("Average Exam Score by Test Preparation")
        axs[1].set_ylabel("Average Score")
        axs[1].set_xlabel("Test Preparation")

        plt.tight_layout()
        plt.savefig(f"{name}_combined.png")
        plt.close()




    elif name == "math_score_distribution":
        plt.figure(figsize=(6, 4))
        sns.histplot(df["exam_score"], bins=10, kde=True)
        plt.title("Math Exam Score Distribution")
        plt.xlabel("Exam Score")
        plt.tight_layout()
        plt.savefig(f"{name}.png")
        plt.close()

    elif name == "predicted_vs_actual_scores":
        plt.figure(figsize=(8,6))
        sns.scatterplot(data=df, x="predicted_score", y="exam_score")
        plt.plot([0, 100], [0, 100], color='red', linestyle='--', label='Perfect Prediction')
        plt.title("Predicted vs. Actual Exam Scores")
        plt.xlabel("Predicted Score")
        plt.ylabel("Actual Score")
        plt.legend()
        plt.tight_layout()
        plt.savefig(f"{name}.png")
        plt.close()

       

        # Line plot of average scores by course
        df_grouped = df.groupby("course_id")[["predicted_score", "exam_score"]].mean().reset_index()

        plt.figure(figsize=(8,6))
        plt.plot(df_grouped["course_id"], df_grouped["predicted_score"], marker='o', label='Predicted')
        plt.plot(df_grouped["course_id"], df_grouped["exam_score"], marker='o', label='Actual')
        plt.title("Average Predicted vs. Actual Scores by Course")
        plt.xlabel("Course")
        plt.ylabel("Score")
        plt.legend()
        plt.tight_layout()
        plt.savefig(f"{name}_lineplot.png")
        plt.close()

