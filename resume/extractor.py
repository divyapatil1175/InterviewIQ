from langchain_ollama import ChatOllama
from typer import prompt


class ResumeExtractor:

    def __init__(self):

        self.llm = ChatOllama(
            model="qwen3:8b",
            temperature=0
        )

    def extract(self, resume_text):

        prompt = f"""
You are an expert resume parser.

Extract:

Name

Email

Phone

Education

Skills

Projects

Experience

Certifications

Achievements

Return ONLY JSON.

Resume:

{resume_text}
"""

        response = self.llm.invoke(prompt)

        return response.content