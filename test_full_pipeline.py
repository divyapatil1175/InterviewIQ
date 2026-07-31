import os
from resume.parser import ResumeParser
from resume.extractor import ResumeExtractor
from interview.manager import InterviewManager
from interview.evaluator import InterviewEvaluator
from reports.pdf_generator import PDFReportGenerator

print("========== STARTING END-TO-END PIPELINE TEST ==========")

# 1. Parsing Resume
print("\n[Step 1] Parsing Resume...")
parser = ResumeParser()
resume_text = parser.extract_text("data/resumes/Divya_Resume.pdf")
print(f"Extracted {len(resume_text)} characters.")

extractor = ResumeExtractor()
profile = extractor.extract(resume_text)
print(f"Extracted Candidate: {profile.name} ({profile.email})")

# 2. Initializing Interview
print("\n[Step 2] Initializing Interview...")
jd = "Python Backend Developer to construct REST APIs, work with database systems, and solve complex algorithms."
manager = InterviewManager(total_questions=3)
manager.initialize_interview(skills=profile.skills, job_description=jd)
print(f"Seeded RAG questions count: {len(manager.retrieved_questions)}")

# 3. Simulating Interview turns
print("\n[Step 3] Simulating Interview turns...")
turn_0 = manager.get_next_question(
    last_user_answer="",
    candidate_profile=profile.model_dump(),
    job_description=jd
)
print(f"\n{turn_0['speaker']} (Lead): {turn_0['text']}")

user_ans_1 = "Hello team, I am Divya. I have experience in Python backend development and building scalable APIs."
print(f"Candidate: {user_ans_1}")

turn_1 = manager.get_next_question(
    last_user_answer=user_ans_1,
    candidate_profile=profile.model_dump(),
    job_description=jd
)
print(f"\n{turn_1['speaker']} ({turn_1['role']}): {turn_1['text']}")

user_ans_2 = "To design REST APIs, I would use frameworks like FastAPI, design clean endpoints following REST principles, and document with Swagger."
print(f"Candidate: {user_ans_2}")

turn_2 = manager.get_next_question(
    last_user_answer=user_ans_2,
    candidate_profile=profile.model_dump(),
    job_description=jd
)
print(f"\n{turn_2['speaker']} ({turn_2['role']}): {turn_2['text']}")

# 4. Evaluating
print("\n[Step 4] Running AI Evaluator...")
evaluator = InterviewEvaluator()
report = evaluator.evaluate(
    candidate_profile=profile.model_dump(),
    job_description=jd,
    transcript=manager.transcript
)
print(f"Overall Score: {report.get('overall_score')}/10")
print(f"Recommendation: {report.get('recommendation')}")

# 5. Generating Report
print("\n[Step 5] Generating PDF report...")
pdf_gen = PDFReportGenerator()
pdf_path = pdf_gen.generate(
    candidate_name=profile.name or "Candidate",
    candidate_email=profile.email or "",
    evaluation_report=report
)
print(f"PDF report successfully saved at: {pdf_path}")
print("========== END-TO-END PIPELINE TEST COMPLETED ==========")
