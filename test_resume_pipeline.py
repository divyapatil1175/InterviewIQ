from resume.parser import ResumeParser
from resume.extractor import ResumeExtractor
from resume.profile import ProfileManager


parser = ResumeParser()

resume_text = parser.extract_text(
    "data/resumes/Divya_Resume.pdf"
)

extractor = ResumeExtractor()

candidate = extractor.extract(resume_text)

manager = ProfileManager()

path = manager.save(candidate, "candidate_profile")

print(candidate)

print("\nSaved at:", path)