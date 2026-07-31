import os

# Model Settings
DEFAULT_MODEL = "qwen2.5:3b"
TEMPERATURE = 0.2

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")

RESUMES_DIR = os.path.join(DATA_DIR, "resumes")
PARSED_DIR = os.path.join(DATA_DIR, "parsed")
REPORTS_DIR = os.path.join(DATA_DIR, "reports")
VECTORDB_DIR = os.path.join(DATA_DIR, "vectordb")
QUESTIONS_DIR = os.path.join(DATA_DIR, "questions")

QUESTION_BANK_PATH = os.path.join(QUESTIONS_DIR, "question_bank.json")

# Interview Settings
DEFAULT_QUESTION_COUNT = 5

# Ensure directory structure exists
for directory in [RESUMES_DIR, PARSED_DIR, REPORTS_DIR, VECTORDB_DIR, QUESTIONS_DIR]:
    os.makedirs(directory, exist_ok=True)
