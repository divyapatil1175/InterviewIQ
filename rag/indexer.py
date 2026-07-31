import json
import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from config.settings import QUESTION_BANK_PATH, VECTORDB_DIR


def get_embeddings():
    """
    Returns the default embeddings model.
    Uses a small local model 'all-MiniLM-L6-v2' which is fast and lightweight.
    """
    return HuggingFaceEmbeddings(
        model_name="all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"}  # Force to run on CPU to avoid CUDA errors
    )


def seed_db(force=False):
    """
    Reads the question bank JSON and indexes it in ChromaDB if not already indexed.
    """
    if not os.path.exists(QUESTION_BANK_PATH):
        print(f"Error: Question bank file not found at {QUESTION_BANK_PATH}")
        return None

    # Check if DB already exists
    db_exists = os.path.exists(VECTORDB_DIR) and len(os.listdir(VECTORDB_DIR)) > 0
    if db_exists and not force:
        print("Vector database already exists. Skipping seeding.")
        # Load and return existing DB
        embeddings = get_embeddings()
        return Chroma(
            persist_directory=VECTORDB_DIR,
            embedding_function=embeddings
        )

    print("Initializing vector database...")
    with open(QUESTION_BANK_PATH, "r", encoding="utf-8") as f:
        questions = json.load(f)

    texts = []
    metadatas = []
    
    for q in questions:
        # We index the question text.
        # Store metadata like category and expected topics to help retrieval or evaluation
        texts.append(q["question"])
        metadatas.append({
            "id": q["id"],
            "category": q["category"],
            "expected_topics": ", ".join(q["expected_topics"])
        })

    embeddings = get_embeddings()
    
    db = Chroma.from_texts(
        texts=texts,
        embedding=embeddings,
        metadatas=metadatas,
        persist_directory=VECTORDB_DIR
    )
    
    print(f"Successfully indexed {len(texts)} questions into ChromaDB.")
    return db
