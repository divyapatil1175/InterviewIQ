import json
import re
from langchain_ollama import ChatOllama
from config.settings import DEFAULT_MODEL, TEMPERATURE
from typing import List, Dict


class InterviewEvaluator:

    def __init__(self):
        self.llm = ChatOllama(
            model=DEFAULT_MODEL,
            temperature=TEMPERATURE
        )

    def _clean_json_response(self, response_text: str) -> str:
        text = response_text.strip()
        match = re.search(r"```?:?json?\s*(\{.*?\})\s*```", text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
        match = re.search(r"(\{.*\})", text, re.DOTALL)
        if match:
            return match.group(1).strip()
        return text

    def evaluate(self, candidate_profile: Dict, job_description: str, transcript: List[Dict]) -> Dict:
        """
        Evaluates the interview performance based on the transcript, candidate resume, and job description.
        Returns a structured evaluation report.
        """
        # Format transcript for prompt
        transcript_str = ""
        last_speaker = ""
        current_qa = []
        
        # We want to pair questions and answers for easier evaluation
        # David -> Candidate -> Alex -> Candidate -> Sarah -> Candidate
        # We can construct Q&A pairs
        temp_q = None
        temp_speaker = None
        
        for turn in transcript:
            speaker = turn.get("speaker")
            text = turn.get("text")
            role = turn.get("role", "Interviewer")
            
            transcript_str += f"{speaker} ({role}): {text}\n\n"
            
            if speaker != "Candidate":
                temp_q = text
                temp_speaker = speaker
            else:
                if temp_q:
                    current_qa.append({
                        "interviewer": temp_speaker,
                        "question": temp_q,
                        "answer": text
                    })
                    temp_q = None

        prompt = f"""
You are an expert technical recruiter and interviewer.
Analyze the candidate's interview transcript, resume, and the target job description to write a detailed, objective candidate evaluation.

Candidate Profile:
Name: {candidate_profile.get('name', 'Candidate')}
Summary: {candidate_profile.get('summary', 'N/A')}
Skills: {', '.join(candidate_profile.get('skills', []))}
Experience: {', '.join(candidate_profile.get('experience', []))}

Target Job Description:
{job_description}

Full Interview Transcript:
---
{transcript_str}
---

Return ONLY a valid JSON object with the following structure:
{{
  "overall_score": 8, // A score out of 10
  "recommendation": "Strong Hire / Hire / Borderline / Reject",
  "category_scores": {{
    "technical_depth": 8, // out of 10
    "communication_skills": 9, // out of 10
    "job_fit": 7, // out of 10
    "problem_solving": 8 // out of 10
  }},
  "strengths": [
    "List of 2-3 specific strengths shown in the interview"
  ],
  "improvements": [
    "List of 2-3 specific areas of improvement or knowledge gaps"
  ],
  "detailed_feedback": [
    {{
      "question_number": 1,
      "interviewer": "David",
      "question": "The question asked...",
      "answer": "The candidate's response...",
      "score": 8, // out of 10
      "feedback": "Analysis of the answer, why it was good or where it lacked details (1-2 sentences)."
    }}
  ]
}}

Ensure that "detailed_feedback" covers every Q&A pair in the transcript.
Return ONLY the raw JSON. Do not include any explanations or markdown besides the JSON object.
"""

        response = self.llm.invoke(prompt)
        cleaned_text = self._clean_json_response(response.content)
        
        try:
            report_data = json.loads(cleaned_text)
            return report_data
        except Exception as e:
            print(f"Error parsing evaluation report JSON: {e}. Raw response: {response.content}")
            
            # Fallback report structure if JSON parsing fails
            return {
                "overall_score": 5,
                "recommendation": "Borderline",
                "category_scores": {
                    "technical_depth": 5,
                    "communication_skills": 5,
                    "job_fit": 5,
                    "problem_solving": 5
                },
                "strengths": ["Completed the mock interview successfully."],
                "improvements": ["Model parsing error - could not extract detailed improvement metrics."],
                "detailed_feedback": [
                    {
                        "question_number": idx + 1,
                        "interviewer": qa["interviewer"],
                        "question": qa["question"],
                        "answer": qa["answer"],
                        "score": 6,
                        "feedback": "Acknowledged response. Detailed evaluation failed to compile."
                    } for idx, qa in enumerate(current_qa)
                ]
            }
