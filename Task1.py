import json
import re
import csv
import logging
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.testclient import TestClient

# ---------------------------------
# 1. Folder configuration
# ---------------------------------

BASE_DIR = Path(__file__).parent
RESUME_DIR = BASE_DIR / "resumes"
PROMPT_DIR = BASE_DIR / "prompts"

RESUME_DIR.mkdir(exist_ok=True)
PROMPT_DIR.mkdir(exist_ok=True)

# ---------------------------------
# 2. Logging configuration
# ---------------------------------

logging.basicConfig(
    filename=BASE_DIR / "validation_log.txt",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# ---------------------------------
# 3. FastAPI application
# ---------------------------------

app = FastAPI(title="AI Resume Analyzer - Task 1")

# ---------------------------------
# 4. Skills and aliases
# ---------------------------------

SKILLS = [
    "Python",
    "SQL",
    "Java",
    "AWS",
    "Docker",
    "Machine Learning",
    "Data Analysis",
    "Communication",
    "Git",
    "FastAPI"
]

ALIASES = {
    "python": ["python", "python programming"],
    "sql": ["sql", "structured query language"],
    "java": ["java"],
    "aws": ["aws", "amazon web services"],
    "docker": ["docker", "containerization"],
    "machine learning": ["machine learning", "ml"],
    "data analysis": ["data analysis", "data analytics"],
    "communication": ["communication", "team communication"],
    "git": ["git", "version control"],
    "fastapi": ["fastapi", "fast api"]
}

# ---------------------------------
# 5. Mock LLM response
# ---------------------------------

def mock_llm_response(resume_text, improved=False):
    """
    Simulates an LLM response.
    No external API connection is required.
    """

    text = resume_text.lower()
    extracted = []

    for skill, aliases in ALIASES.items():

        if improved:
            found = any(alias in text for alias in aliases)
        else:
            found = skill in text

        if found:
            extracted.append(skill)

    return json.dumps({
        "skills": extracted,
        "score": round(
            len(extracted) / len(SKILLS) * 100, 2
        )
    })


# ---------------------------------
# 6. Safe JSON extraction with retry
# ---------------------------------

def extract_skills(resume_text, improved=False):

    for attempt in range(2):

        try:
            response = mock_llm_response(
                resume_text,
                improved
            )

            result = json.loads(response)

            if not isinstance(result.get("skills"), list):
                raise ValueError("Invalid skills format")

            return result

        except (json.JSONDecodeError, ValueError) as error:

            logger.warning(
                "Invalid LLM response. Attempt %s: %s",
                attempt + 1,
                error
            )

    raise ValueError("Unable to extract valid JSON")


# ---------------------------------
# 7. Resume upload API
# ---------------------------------

@app.post("/analyze")
async def analyze_resume(file: UploadFile = File(...)):

    if not file.filename.lower().endswith((".txt", ".pdf")):
        raise HTTPException(
            status_code=400,
            detail="Only TXT and PDF files are allowed"
        )

    content = await file.read()

    if not content.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume file is empty"
        )

    try:
        resume_text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(
            status_code=400,
            detail="Invalid text encoding"
        )

    result = extract_skills(resume_text, improved=True)

    logger.info("Resume analyzed successfully")

    return result


# ---------------------------------
# 8. Golden dataset - 8 resumes
# ---------------------------------

GOLDEN_SET = [
    {
        "name": "resume1.txt",
        "text": "Python SQL AWS Docker",
        "expected": ["python", "sql", "aws", "docker"]
    },
    {
        "name": "resume2.txt",
        "text": "Java SQL Git FastAPI",
        "expected": ["java", "sql", "git", "fastapi"]
    },
    {
        "name": "resume3.txt",
        "text": "Python ML Data Analytics",
        "expected": ["python", "machine learning", "data analysis"]
    },
    {
        "name": "resume4.txt",
        "text": "Amazon Web Services Python SQL",
        "expected": ["aws", "python", "sql"]
    },
    {
        "name": "resume5.txt",
        "text": "Containerization Java Team Communication",
        "expected": ["docker", "java", "communication"]
    },
    {
        "name": "resume6.txt",
        "text": "Python Programming Version Control",
        "expected": ["python", "git"]
    },
    {
        "name": "resume7.txt",
        "text": "Structured Query Language Machine Learning Fast API",
        "expected": ["sql", "machine learning", "fastapi"]
    },
    {
        "name": "resume8.txt",
        "text": "Data Analysis AWS Docker Communication",
        "expected": ["data analysis", "aws", "docker", "communication"]
    }
]


# ---------------------------------
# 9. Precision and Recall
# ---------------------------------

def calculate_metrics(expected, predicted):

    expected = set(expected)
    predicted = set(predicted)

    true_positive = len(expected & predicted)
    false_positive = len(predicted - expected)
    false_negative = len(expected - predicted)

    precision = (
        true_positive / len(predicted)
        if predicted else 0
    )

    recall = (
        true_positive / len(expected)
        if expected else 0
    )

    f1_score = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0
    )

    return {
        "precision": round(precision, 2),
        "recall": round(recall, 2),
        "f1_score": round(f1_score, 2)
    }


# ---------------------------------
# 10. Evaluation function
# ---------------------------------

def run_evaluation(improved=False):

    results = []

    for resume in GOLDEN_SET:

        result = extract_skills(
            resume["text"],
            improved=improved
        )

        metrics = calculate_metrics(
            resume["expected"],
            result["skills"]
        )

        results.append({
            "resume": resume["name"],
            "expected": resume["expected"],
            "extracted": result["skills"],
            "precision": metrics["precision"],
            "recall": metrics["recall"],
            "f1_score": metrics["f1_score"]
        })

    return results


# ---------------------------------
# 11. Save CSV results
# ---------------------------------

def save_csv(results):

    csv_path = BASE_DIR / "task1_results.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as file:

        writer = csv.DictWriter(
            file,
            fieldnames=[
                "resume",
                "expected",
                "extracted",
                "precision",
                "recall",
                "f1_score"
            ]
        )

        writer.writeheader()

        for row in results:
            writer.writerow({
                **row,
                "expected": ", ".join(row["expected"]),
                "extracted": ", ".join(row["extracted"])
            })

    print("CSV results saved successfully.")


# ---------------------------------
# 12. Main evaluation
# ---------------------------------

def main():

    print("\nAI RESUME ANALYZER - TASK 1")
    print("--------------------------------")

    # First run - Original prompt
    first_run = run_evaluation(improved=False)

    # Second run - Improved prompt
    second_run = run_evaluation(improved=True)

    def average(results, key):
        return round(
            sum(row[key] for row in results) / len(results),
            2
        )

    original_precision = average(first_run, "precision")
    original_recall = average(first_run, "recall")

    improved_precision = average(second_run, "precision")
    improved_recall = average(second_run, "recall")

    original_score = average(first_run, "f1_score")
    improved_score = average(second_run, "f1_score")

    score_difference = round(
        improved_score - original_score, 2
    )

    # Save final CSV
    save_csv(second_run)

    # Save JSON results
    report = {
        "total_resumes": len(GOLDEN_SET),
        "original_run": {
            "precision": original_precision,
            "recall": original_recall,
            "average_f1_score": original_score
        },
        "improved_run": {
            "precision": improved_precision,
            "recall": improved_recall,
            "average_f1_score": improved_score
        },
        "average_score_difference": score_difference
    }

    with open(
        BASE_DIR / "validation_results.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(report, file, indent=4)

    print("\nOriginal Prompt Results")
    print("Precision:", original_precision)
    print("Recall:", original_recall)
    print("Average F1:", original_score)

    print("\nImproved Prompt Results")
    print("Precision:", improved_precision)
    print("Recall:", improved_recall)
    print("Average F1:", improved_score)

    print("\nAverage Score Difference:", score_difference)

    logger.info("Task 1 evaluation completed")

    print("\nTask 1 Evaluation Completed Successfully!")


if __name__ == "__main__":
    main()