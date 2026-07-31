import os
from reports.pdf_generator import PDFReportGenerator

generator = PDFReportGenerator()

report_data = {
    "overall_score": 8,
    "recommendation": "Strong Hire",
    "category_scores": {
        "technical_depth": 8,
        "communication_skills": 9,
        "job_fit": 7,
        "problem_solving": 8
    },
    "strengths": [
        "Demonstrated experience in database record keeping and supervision",
        "Clear and concise explanations of relational databases vs NoSQL",
        "Strong problem-solving capability under pressure"
    ],
    "improvements": [
        "Could expand more on index rebuild schedules",
        "Should mention specific schema design tools they are familiar with"
    ],
    "detailed_feedback": [
        {
            "question_number": 1,
            "interviewer": "David",
            "question": "Can you introduce yourself and tell us what excites you about this role?",
            "answer": "Hi, I am John. I have spent four years managing database records. I'm excited about this DBA role to grow my operations skills.",
            "score": 9,
            "feedback": "Clear introduction and aligned career goals."
        },
        {
            "question_number": 2,
            "interviewer": "Alex",
            "question": "What is the difference between SQL and NoSQL databases?",
            "answer": "SQL is relational with fixed schemas, NoSQL is document-based with dynamic schemas. SQL for transactions, NoSQL for scale.",
            "score": 8,
            "feedback": "Good answer covering the main distinctions clearly."
        }
    ]
}

filepath = os.path.join("data", "reports", "test_report.pdf")
print("Generating PDF...")
path = generator.generate("John W. Smith", "jwsmith@colostate.edu", report_data, filepath)
print("Saved PDF at:", path)
print("File exists:", os.path.exists(path))
