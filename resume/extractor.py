import json
import re
from langchain_ollama import ChatOllama
from config.settings import DEFAULT_MODEL
from resume.schema import CandidateProfile


class ResumeExtractor:

    def __init__(self):
        self.llm = ChatOllama(
            model=DEFAULT_MODEL,
            temperature=0
        )

    def _clean_json_response(self, response_text: str) -> str:
        """
        Cleans the LLM response to extract valid JSON content.
        Handles markdown blocks like ```json ... ``` or raw text surrounding JSON.
        """
        text = response_text.strip()
        
        # Look for markdown code blocks first
        match = re.search(r"```?:?json?\s*(\{.*?\})\s*```", text, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1).strip()
            
        # Look for the first '{' and last '}' to extract raw JSON object
        match = re.search(r"(\{.*\})", text, re.DOTALL)
        if match:
            return match.group(1).strip()
            
        return text

    def _normalize_education(self, edu) -> str:
        if not edu:
            return ""
        if isinstance(edu, str):
            return edu.strip()
        if isinstance(edu, dict):
            school = edu.get("school") or edu.get("institution") or ""
            degree = edu.get("degree") or edu.get("degrees") or ""
            if isinstance(degree, list):
                degree = ", ".join(map(str, degree))
            year = edu.get("graduation_year") or edu.get("graduation_years") or edu.get("year") or ""
            if isinstance(year, list):
                year = ", ".join(map(str, year))
            
            parts = [str(p).strip() for p in [degree, school, year] if p]
            if parts:
                return " | ".join(parts)
            return str(edu)
        return str(edu)

    def _normalize_experience(self, exp) -> str:
        if not exp:
            return ""
        if isinstance(exp, str):
            return exp.strip()
        if isinstance(exp, dict):
            title = exp.get("title") or exp.get("role") or ""
            company = exp.get("company") or exp.get("employer") or ""
            dates = exp.get("dates") or exp.get("duration") or ""
            desc = exp.get("description") or exp.get("responsibilities") or exp.get("details") or ""
            if isinstance(desc, list):
                desc = "; ".join(map(str, desc))
                
            header = " | ".join([str(t).strip() for t in [title, company, dates] if t])
            if header and desc:
                return f"{header}: {str(desc).strip()}"
            elif header:
                return header
            return str(exp)
        return str(exp)

    def extract(self, resume_text: str) -> CandidateProfile:
        prompt = f"""
You are an expert resume parser.
Extract key candidate details from the resume below.

Return ONLY a valid JSON object. Do not explain, do not add introductory text, just return the JSON object.

Required JSON structure:
{{
  "name": "Candidate's full name",
  "email": "Candidate's email",
  "phone": "Candidate's phone number",
  "linkedin": "Candidate's LinkedIn URL (if any, else null)",
  "github": "Candidate's GitHub URL (if any, else null)",
  "portfolio": "Candidate's Portfolio URL (if any, else null)",
  "education": ["List of schools, degrees, majors, and graduation years"],
  "experience": ["List of job titles, companies, dates, and key responsibilities"],
  "skills": ["List of technical skills, languages, tools, frameworks"],
  "projects": ["List of project names, tech stack used, and brief descriptions"],
  "certifications": ["List of certifications"],
  "achievements": ["List of key achievements or awards"],
  "summary": "A brief summary of the candidate's professional profile"
}}

Resume Content:
---
{resume_text}
---
"""

        response = self.llm.invoke(prompt)
        cleaned_text = self._clean_json_response(response.content)
        
        try:
            json_data = json.loads(cleaned_text)
            
            # Normalize Lists
            list_fields = ["education", "experience", "skills", "projects", "certifications", "achievements"]
            for field in list_fields:
                if field not in json_data or json_data[field] is None:
                    json_data[field] = []
                elif not isinstance(json_data[field], list):
                    json_data[field] = [json_data[field]]
            
            # Map elements
            json_data["education"] = [self._normalize_education(e) for e in json_data["education"] if e]
            json_data["experience"] = [self._normalize_experience(e) for e in json_data["experience"] if e]
            json_data["skills"] = [str(s).strip() for s in json_data["skills"] if s]
            json_data["projects"] = [str(p).strip() for p in json_data["projects"] if p]
            json_data["certifications"] = [str(c).strip() for c in json_data["certifications"] if c]
            json_data["achievements"] = [str(a).strip() for a in json_data["achievements"] if a]

            return CandidateProfile(**json_data)
        except Exception as e:
            print(f"Error parsing resume JSON: {e}. Raw response: {response.content}")
            return CandidateProfile(
                name="Unknown Candidate",
                summary="Error extracting profile details. Please verify the resume content."
            )