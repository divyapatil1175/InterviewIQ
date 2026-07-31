from interview.evaluator import InterviewEvaluator

evaluator = InterviewEvaluator()

candidate_profile = {
    "name": "John W. Smith",
    "summary": "Four years experience in early childhood development...",
    "education": ["BS in Early Childhood Development - University of Arkansas"],
    "experience": ["Counseling Supervisor - Wesley Center"],
    "skills": ["Communication", "Database record keeping"],
    "projects": []
}

job_desc = "Junior Database Administrator to organize documentation, manage databases, and query reports."

transcript = [
    {
        "speaker": "David",
        "role": "Panel Coordinator & Lead",
        "text": "Good morning, John. Thank you for joining us. Can you introduce yourself and tell us what excites you about this role?"
    },
    {
        "speaker": "Candidate",
        "text": "Hi, I am John. I have spent four years managing database records and supervising counselors. I'm excited about this DBA role because I want to expand my skills in database operations."
    },
    {
        "speaker": "Alex",
        "role": "Technical Lead",
        "text": "Thanks John. What is the difference between SQL and NoSQL databases, and when would you use one over the other?"
    },
    {
        "speaker": "Candidate",
        "text": "SQL databases are relational and structured with schemas, while NoSQL are non-relational and document-based. I'd use SQL when data integrity and ACID transactions are critical, and NoSQL when I need quick scaling and flexible schemas."
    },
    {
        "speaker": "Sarah",
        "role": "HR & Behavioral Manager",
        "text": "Great explanation. Can you tell me about a time when you had to meet a tight deadline with incomplete information?"
    },
    {
        "speaker": "Candidate",
        "text": "At my last job, we had to compile placement records for 150 clients with missing details. I prioritized the most critical fields, contacted the local coordinators to fill in the blanks, and completed the delivery on time."
    },
    {
        "speaker": "David",
        "role": "Panel Coordinator & Lead",
        "text": "Thank you, John. That wraps up our interview. Do you have any questions for us?"
    },
    {
        "speaker": "Candidate",
        "text": "Yes, I was wondering what are the main training opportunities for this role?"
    }
]

print("Evaluating mock interview...")
report = evaluator.evaluate(
    candidate_profile=candidate_profile,
    job_description=job_desc,
    transcript=transcript
)

print("\nEvaluation Report Generated:")
print(f"Overall Score: {report.get('overall_score')}/10")
print(f"Recommendation: {report.get('recommendation')}")
print(f"Strengths: {report.get('strengths')}")
print(f"Improvements: {report.get('improvements')}")
print("\nDetailed Feedback:")
for q in report.get('detailed_feedback', []):
    print(f"\nQ{q.get('question_number')}: {q.get('question')}")
    print(f"A: {q.get('answer')}")
    print(f"Score: {q.get('score')}/10")
    print(f"Feedback: {q.get('feedback')}")
