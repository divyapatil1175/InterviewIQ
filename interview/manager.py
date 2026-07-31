from typing import List, Dict
from agents.coordinator import InterviewCoordinator
from rag.retriever import QuestionRetriever


class InterviewManager:

    def __init__(self, total_questions: int = 5):
        self.total_questions = total_questions
        self.coordinator = InterviewCoordinator(total_questions=total_questions)
        self.retriever = QuestionRetriever()
        
        # State variables
        self.current_index = 0
        self.transcript: List[Dict] = []
        self.retrieved_questions: List[Dict] = []
        self.is_completed = False

    def initialize_interview(self, skills: List[str], job_description: str):
        """
        Retrieves the RAG questions based on candidate skills and job description.
        Reset session state.
        """
        self.current_index = 0
        self.transcript = []
        self.is_completed = False
        
        # We need N-2 questions since the Lead handles index 0 (intro) and index N-1 (outro)
        rag_limit = max(1, self.total_questions - 2)
        self.retrieved_questions = self.retriever.retrieve(
            skills=skills,
            job_description=job_description,
            limit=rag_limit
        )

    def get_next_question(self, last_user_answer: str, candidate_profile: Dict, job_description: str) -> Dict:
        """
        Advances the state with the user's answer, and generates the next question from the active agent.
        """
        if self.is_completed:
            return {"speaker": "System", "text": "Interview is already completed."}

        # If it's not the first question, record candidate's answer
        if self.current_index > 0 and last_user_answer:
            self.transcript.append({
                "speaker": "Candidate",
                "text": last_user_answer
            })

        # Get active agent
        agent = self.coordinator.get_active_agent(self.current_index)
        
        # Find transition instruction
        instruction = self.coordinator.generate_turn_instruction(
            question_index=self.current_index,
            total_questions=self.total_questions,
            last_user_answer=last_user_answer if self.current_index > 0 else ""
        )
        
        # Get matching retrieved question (if intermediate turn)
        retrieved_q = ""
        # The retrieved questions map to indices 1 to total_questions - 2
        if 0 < self.current_index < self.total_questions - 1:
            q_idx = self.current_index - 1
            if q_idx < len(self.retrieved_questions):
                retrieved_q = self.retrieved_questions[q_idx]["question"]

        # Generate response from the agent
        response_text = agent.generate_response(
            candidate_profile=candidate_profile,
            job_description=job_description,
            retrieved_question=retrieved_q,
            transcript=self.transcript,
            instruction=instruction
        )
        
        # Record agent's response in transcript
        self.transcript.append({
            "speaker": agent.name,
            "role": agent.role,
            "text": response_text
        })
        
        # Construct the turn result
        turn_result = {
            "speaker": agent.name,
            "role": agent.role,
            "text": response_text,
            "index": self.current_index
        }

        # Advance current index
        self.current_index += 1
        if self.current_index >= self.total_questions:
            self.is_completed = True
            
        return turn_result
