from resume.parser import ResumeParser

parser = ResumeParser()

text = parser.extract_text(
    "data/resumes/Divya_Resume.pdf"
)

print(text)