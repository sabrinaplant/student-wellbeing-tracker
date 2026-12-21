import pandas as pd
import numpy as np

# Loading my grades CSV file
grades_path = "data/grades.csv"  
grades_df = pd.read_csv(grades_path)

# Set random seed for reproducibility
np.random.seed(42)

# Function to generate predicted_score within +- 15% of exam_score
def generate_predicted(row):
    variation = row["exam_score"] * 0.15
    lower = max(0, int(row["exam_score"] - variation))
    upper = min(100, int(row["exam_score"] + variation))
    return np.random.randint(lower, upper + 1)

# Apply the function
grades_df["predicted_score"] = grades_df.apply(generate_predicted, axis=1)

# Save the updated CSV 
grades_df.to_csv("grades_with_predictions.csv", index=False)

# Display result
print(grades_df.head())
