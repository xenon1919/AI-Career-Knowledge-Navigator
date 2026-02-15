import os
import spacy
import pandas as pd

# Load NLP model
nlp = spacy.load("en_core_web_sm")

# Path to job files
folder_path = "data/jobs"

# Predefined skill & tool vocabulary (expand anytime)
KNOWN_SKILLS = [
    "Python", "SQL", "Machine Learning", "Deep Learning", "Statistics",
    "Data Analysis", "NLP", "Computer Vision", "TensorFlow", "PyTorch",
    "Scikit-learn", "Pandas", "NumPy", "Matplotlib", "Seaborn",
    "Tableau", "Power BI", "Excel", "Docker", "Kubernetes",
    "AWS", "Spark", "Kafka", "Airflow", "MLflow",
    "OpenCV", "Transformers", "LangChain", "HuggingFace",
    "Neo4j", "NetworkX", "Ray", "R"
]

data = []

for filename in os.listdir(folder_path):
    if filename.endswith(".txt"):
        with open(os.path.join(folder_path, filename), "r", encoding="utf-8") as file:
            text = file.read()

            # Extract role from first line
            role_line = text.split("\n")[0]
            role = role_line.replace("Role:", "").strip()

            # Match known skills inside text
            extracted_skills = []

            for skill in KNOWN_SKILLS:
                if skill.lower() in text.lower():
                    extracted_skills.append(skill)

            data.append({
                "file": filename,
                "role": role,
                "extracted_terms": list(set(extracted_skills))
            })

# Convert to dataframe
df = pd.DataFrame(data)

# Save structured output
df.to_csv("processed_jobs.csv", index=False)

print("Clean skill extraction complete. Saved to processed_jobs.csv")
