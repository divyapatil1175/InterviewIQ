from langchain_community.vectorstores import Chroma
from rag.indexer import get_embeddings, seed_db
from typing import List, Dict


class QuestionRetriever:

    def __init__(self):
        # Ensure database is initialized
        self.db = seed_db()
        if not self.db:
            # Fallback load
            self.db = Chroma(
                persist_directory="data/vectordb",
                embedding_function=get_embeddings()
            )

    def retrieve(self, skills: List[str], job_description: str, limit: int = 5) -> List[Dict]:
        """
        Retrieves relevant questions from the vector store matching candidate skills
        and target job description.
        """
        # If no skills are parsed, default to a broad query using the job description
        queries = []
        if skills:
            # Add specific skill queries
            queries.extend(skills[:3])
            
        # Combine job description context
        queries.append(job_description[:300]) # first 300 chars of JD
        
        results = []
        seen_ids = set()
        
        # Query vector store for each query term
        for query in queries:
            if not query.strip():
                continue
            docs = self.db.similarity_search(query, k=limit)
            for doc in docs:
                q_id = doc.metadata.get("id")
                if q_id not in seen_ids:
                    seen_ids.add(q_id)
                    results.append({
                        "id": q_id,
                        "question": doc.page_content,
                        "category": doc.metadata.get("category"),
                        "expected_topics": doc.metadata.get("expected_topics", "").split(", ")
                    })
        
        # If we have too few questions, supplement with behavioral questions from the bank
        if len(results) < limit:
            # Add general behavioral questions or top questions from similarity search on "behavioral"
            extra_docs = self.db.similarity_search("behavioral interview conflict team situation", k=limit)
            for doc in extra_docs:
                q_id = doc.metadata.get("id")
                if q_id not in seen_ids:
                    seen_ids.add(q_id)
                    results.append({
                        "id": q_id,
                        "question": doc.page_content,
                        "category": doc.metadata.get("category"),
                        "expected_topics": doc.metadata.get("expected_topics", "").split(", ")
                    })

        # Return up to limit questions
        return results[:limit]
