from langchain_ollama import ChatOllama
from config.settings import DEFAULT_MODEL, TEMPERATURE
from typing import List, Dict


class BaseInterviewer:
    """
    Base class for all interviewer agents in the panel.
    """
    def __init__(self, name: str, role: str, persona: str):
        self.name = name
        self.role = role
        self.persona = persona
        self.llm = ChatOllama(
            model=DEFAULT_MODEL,
            temperature=TEMPERATURE
        )

    def generate_response(self, 
                          candidate_profile: Dict, 
                          job_description: str, 
                          retrieved_question: str, 
                          transcript: List[Dict], 
                          instruction: str) -> str:
        """
        Generates the next question or response for the interview.
        """
        # Format the conversation history
        history_str = ""
        for turn in transcript:
            speaker = turn.get("speaker")
            text = turn.get("text")
            history_str += f"{speaker}: {text}\n\n"

        # Candidate Details summary
        cand_details = f"""
Name: {candidate_profile.get('name', 'Candidate')}
Summary: {candidate_profile.get('summary', 'N/A')}
Education: {', '.join(candidate_profile.get('education', []))}
Experience: {', '.join(candidate_profile.get('experience', []))}
Skills: {', '.join(candidate_profile.get('skills', []))}
Projects: {', '.join(candidate_profile.get('projects', []))}
"""

        system_prompt = f"""
You are {self.name}, the {self.role} on an interview panel.
Your Persona: {self.persona}

Candidate Profile:
{cand_details}

Target Job Description:
{job_description}

Conversation History so far:
{history_str if history_str else "(Interview is just starting)"}

Direct Instruction for your turn:
{instruction}

Retrieved Reference Question:
{retrieved_question if retrieved_question else "N/A"}

Formulate your response as {self.name}. 
- Keep your response professional, engaging, and concise (under 3 sentences).
- Do not repeat questions already asked.
- Ask exactly ONE clear question for the candidate to answer.
- Focus strictly on your role and do not speak on behalf of other panel members or the candidate.
"""

        res = self.llm.invoke(system_prompt)
        return res.content.strip()


class PanelLeadAgent(BaseInterviewer):
    def __init__(self):
        super().__init__(
            name="David",
            role="Panel Coordinator & Lead",
            persona="Friendly, welcoming, structured, and professional. Focuses on setting the agenda, introducing the team, coordinating transitions, and closing the interview."
        )


class TechnicalInterviewerAgent(BaseInterviewer):
    def __init__(self):
        super().__init__(
            name="Alex",
            role="Technical Lead",
            persona="Analytical, detail-oriented, and supportive but rigorous. Focuses on testing technical depth, coding practices, system design decisions, and projects mentioned in the candidate's resume."
        )


class HRInterviewerAgent(BaseInterviewer):
    def __init__(self):
        super().__init__(
            name="Sarah",
            role="HR & Behavioral Manager",
            persona="Empathetic, observant, and focus-driven. Evaluates soft skills, teamwork, handling conflict, adaptability, career alignment, and behavioral scenario questions."
        )
