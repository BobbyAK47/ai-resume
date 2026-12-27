AI Resume Analyzer – Task 1

1. Project Purpose

The AI Resume Analyzer is a Python-based application that analyzes resume text and identifies technical and soft skills.

It extracts skills such as Python, SQL, Java, AWS, Docker, Machine Learning, and FastAPI.

The application also calculates a skill matching score using the extracted skills.

2. Architecture

The project uses the following components:

* Python: Main programming language.
* FastAPI: Provides the resume upload API.
* JSON: Stores structured skill extraction results.
* Logging: Records application activities and errors.
* CSV: Stores evaluation results.
* Golden Dataset: Contains 8 sample resumes for testing.
* Precision, Recall and F1 Score: Measures extraction performance.

Application Flow

1. User uploads a resume.
2. The API reads the uploaded file.
3. The application extracts skills using predefined keywords and aliases.
4. The skills are converted into JSON output.
5. The application calculates evaluation metrics.
6. Results are saved in CSV and JSON files.

3. Project Structure

Second_Half/
│
├── resumes/
├── prompts/
├── Task1.py
├── Task2.py
├── test_api.py
├── requirements.txt
├── README.md
├── validation_log.txt
├── task1_results.csv
└── validation_results.json

4. Setup Instructions

Step 1: Install Python

Install Python 3.10 or above.

Step 2: Install Dependencies

pip install -r requirements.txt

The required packages include:

* fastapi
* uvicorn
* python-multipart

Step 3: Run the Evaluation

python Task1.py

Step 4: Start the FastAPI Server

uvicorn Task1:app --reload

Step 5: Open API Documentation

Open this URL in your browser:

http://127.0.0.1:8000/docs

5. Environment Configuration

The current project uses a mock LLM response.

No external API key or environment variable is required.

The .env.example file is included for future API integration.

6. API Usage

Endpoint

POST /analyze

Example cURL

curl -X POST "http://127.0.0.1:8000/analyze" \
  -F "file=@resume.txt"

Example Input

Python SQL AWS Docker FastAPI

Example Output

{
    "skills": [
        "python",
        "sql",
        "aws",
        "docker",
        "fastapi"
    ],
    "score": 50.0
}

7. Evaluation Metrics

The application uses three metrics:

* Precision: Measures how many extracted skills are correct.
* Recall: Measures how many expected skills were identified.
* F1 Score: Combines precision and recall into one score.

The evaluation uses 8 sample resumes from the golden dataset.

The original and improved extraction approaches are compared.

8. Limitations

* The current implementation uses a mock LLM, not a real AI model.
* Skill extraction depends on predefined keywords and aliases.
* The score represents skill coverage, not overall resume quality.
* PDF text extraction is not implemented yet, even though the upload endpoint currently allows a PDF filename.
* The evaluation dataset contains only 8 sample resumes.
* The retry mechanism validates JSON but does not call an external LLM again.

9. Fairness Note

The resume analyzer evaluates only predefined skills.

It should not be used as the only basis for hiring decisions.

Different candidates may describe similar skills using different words.

The system may miss skills that are not included in its keyword list.

Human review is necessary to ensure fair evaluation.

10. Conclusion

The project demonstrates resume skill extraction, FastAPI integration, structured JSON output, logging, and evaluation using Precision, Recall, and F1 Score.

It also compares original and improved skill extraction approaches.