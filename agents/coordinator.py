from typing import List, Dict
from agents.panel import PanelLeadAgent, TechnicalInterviewerAgent, HRInterviewerAgent


class InterviewCoordinator:

    def __init__(self, total_questions: int = 5):
        self.total_questions = total_questions
        self.lead = PanelLeadAgent()
        self.tech = TechnicalInterviewerAgent()
        self.hr = HRInterviewerAgent()
        
        # Build the schedule of agent names for each question index (0-indexed)
        # For example, if total_questions = 5:
        # Index 0: David (Intro & Warm up)
        # Index 1: Alex (Tech Q1)
        # Index 2: Sarah (HR Q1)
        # Index 3: Alex (Tech Q2)
        # Index 4: David (Wrap up)
        self.schedule = self._build_schedule()

    def _build_schedule(self) -> List[str]:
        if self.total_questions <= 2:
            return ["David", "David"]
            
        schedule = ["David"]  # Start with lead
        
        # Fill intermediate questions with Tech and HR
        for idx in range(1, self.total_questions - 1):
            if idx % 2 == 1:
                schedule.append("Alex")  # Odd indices go to Tech
            else:
                schedule.append("Sarah")  # Even indices go to HR
                
        schedule.append("David")  # End with lead
        return schedule

    def get_active_agent(self, question_index: int):
        """
        Returns the Agent instance corresponding to the current question index.
        """
        if question_index >= len(self.schedule):
            return self.lead
            
        agent_name = self.schedule[question_index]
        if agent_name == "Alex":
            return self.tech
        elif agent_name == "Sarah":
            return self.hr
        else:
            return self.lead

    def generate_turn_instruction(self, question_index: int, total_questions: int, last_user_answer: str) -> str:
        """
        Generates custom instructions for the agent based on the interview stage and candidate's last answer.
        """
        if question_index == 0:
            return (
                "Start the interview. Greet the candidate, introduce yourself (David, the Panel Coordinator), "
                "Alex (Technical Lead), and Sarah (HR Manager). Ask the candidate to briefly introduce themselves "
                "and share what excites them about this role."
            )
            
        if question_index == total_questions - 1:
            return (
                f"The candidate's last response was: '{last_user_answer}'. Acknowledge it briefly and warmly. "
                "Explain that this was the final question. Ask the candidate if they have any questions for the panel, "
                "and conclude the interview by explaining the next steps."
            )
            
        # Intermediate questions
        agent_name = self.schedule[question_index]
        role_focus = "technical skills, coding, databases, system design, or engineering projects" if agent_name == "Alex" else "behavioral experiences, soft skills, team collaboration, conflicts, or culture fit"
        
        instruction = f"The candidate's last response was: '{last_user_answer}'. "
        
        if last_user_answer:
            instruction += (
                f"Acknowledge the candidate's response in a brief, conversational way (max 1 sentence). "
                f"Then, transition and ask the Reference Question below, focusing on {role_focus}."
            )
        else:
            instruction += f"Ask the Reference Question below, focusing on {role_focus}."
            
        return instruction
