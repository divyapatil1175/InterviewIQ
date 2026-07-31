from rag.indexer import seed_db
from rag.retriever import QuestionRetriever

print("Seeding database...")
db = seed_db(force=True)

print("\nTesting retrieval...")
retriever = QuestionRetriever()
skills = ["Python", "React", "Docker"]
jd = "Looking for a Software Engineer with Python and frontend skills like React to build scalable services."

questions = retriever.retrieve(skills=skills, job_description=jd, limit=4)

print(f"\nRetrieved {len(questions)} questions:")
for idx, q in enumerate(questions, 1):
    print(f"\n[{idx}] Category: {q['category']}")
    print(f"Question: {q['question']}")
    print(f"Expected Topics: {q['expected_topics']}")
