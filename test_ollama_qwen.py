from langchain_ollama import ChatOllama

llm = ChatOllama(model="qwen2.5:3b", temperature=0)

resume_text = """
Functional Resume Sample 
John W. Smith  
2002 Front Range Way Fort Collins, CO 80525  
jwsmith@colostate.edu 
Career Summary 
Four years experience in early childhood development with a diverse background in the care of 
special needs children and adults.  
Adult Care Experience 
 Determined work placement for 150 special needs adult clients.  
 Maintained client databases and records.  
 Coordinated client contact with local health care professionals on a monthly basis.     
 Managed 25 volunteer workers.     
Childcare Experience 
 Coordinated service assignments for 20 part-time counselors and 100 client families. 
 Oversaw daily activity and outing planning for 100 clients.  
 Assisted families of special needs clients with researching financial assistance and 
healthcare. 
 Assisted teachers with managing daily classroom activities.    
 Oversaw daily and special student activities.     
Employment History  
1999-2002 
Counseling Supervisor, The Wesley Center, Little Rock, Arkansas.    
1997-1999 
Client Specialist, Rainbow Special Care Center, Little Rock, Arkansas  
1996-1997 
Teachers Assistant, Cowell Elementary, Conway, Arkansas     
Education 
University of Arkansas at Little Rock, Little Rock, AR  
 BS in Early Childhood Development (1999) 
 BA in Elementary Education (1998) 
 GPA (4.0 Scale):  Early Childhood Development  3.8, Elementary Education  3.5, 
Overall 3.4.  
 Deans List, Chancellors List
"""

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

print("Invoking resume parsing with Qwen 2.5 3B...")
res = llm.invoke(prompt)
print("Result length:", len(res.content))
print("Result content:")
print(res.content)
