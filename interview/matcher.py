import json
import re
from langchain_ollama import ChatOllama
from config.settings import DEFAULT_MODEL, TEMPERATURE
from typing import Dict


class JDMatcher:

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

    def analyze_fit(self, candidate_profile: Dict, job_description: str) -> Dict:
        """
        Analyzes the fit between the candidate's profile and the target job description.
        Returns matching skills, missing skills, and a match score.
        """
        prompt = f"""
You are an expert technical recruiter and resume analyst.
Analyze the candidate's profile against the target job description to determine their compatibility.

Candidate Profile:
Name: {candidate_profile.get('name', 'Candidate')}
Summary: {candidate_profile.get('summary', 'N/A')}
Skills: {', '.join(candidate_profile.get('skills', []))}
Experience: {', '.join(candidate_profile.get('experience', []))}

Target Job Description:
{job_description}

Return ONLY a valid JSON object with the following structure:
{{
  "match_score": 75, // Integer between 0 and 100 representing overall compatibility
  "matching_skills": [
    "List of key skills/technologies mentioned in both the resume and job description"
  ],
  "missing_skills": [
    "List of key skills/technologies required in the job description but not explicitly found in the resume"
  ],
  "analysis_summary": "A brief analysis (2-3 sentences) of the candidate's overall fit and recommendations on what technical gaps they should address."
}}

Return ONLY the raw JSON. Do not include any explanations or markdown besides the JSON object.
"""

        response = self.llm.invoke(prompt)
        cleaned_text = self._clean_json_response(response.content)
        
        try:
            analysis = json.loads(cleaned_text)
            
            # Sanity checks
            if "match_score" not in analysis:
                analysis["match_score"] = 50
            if "matching_skills" not in analysis:
                analysis["matching_skills"] = []
            if "missing_skills" not in analysis:
                analysis["missing_skills"] = []
            if "analysis_summary" not in analysis:
                analysis["analysis_summary"] = "Could not parse analysis summary."
                
            return analysis
        except Exception as e:
            print(f"Error parsing JD Matcher JSON: {e}. Raw response: {response.content}")
            return {
                "match_score": 50,
                "matching_skills": [],
                "missing_skills": ["Error analyzing missing skills."],
                "analysis_summary": "An error occurred during compatibility matching. Proceeding to the interview simulation."
            }
