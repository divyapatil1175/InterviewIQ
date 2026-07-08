from typing import List, Optional
from pydantic import BaseModel


class CandidateProfile(BaseModel):

    name: Optional[str] = None

    email: Optional[str] = None

    phone: Optional[str] = None

    linkedin: Optional[str] = None

    github: Optional[str] = None

    portfolio: Optional[str] = None

    education: List[str] = []

    experience: List[str] = []

    skills: List[str] = []

    projects: List[str] = []

    certifications: List[str] = []

    achievements: List[str] = []

    summary: Optional[str] = None