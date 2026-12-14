from datetime import date
from pathlib import Path
from typing import List, Literal, Optional
from pydantic import BaseModel, Field, HttpUrl, field_validator


class Profile(BaseModel):
    name: str = Field(..., min_length=2)
    headline: str = Field(..., min_length=5)
    location: str
    email: str
    phone: str
    links: dict[str, HttpUrl]
    summary: str = Field(..., min_length=20)
    photo_path: Optional[str] = None


class EducationItem(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9_]+$")
    institution: str
    degree: str
    start_date: str
    end_date: str
    status: Literal["completed", "in_progress"]
    grade: str
    relevant_coursework: List[str] = Field(default_factory=list)


class CertificationItem(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9_]+$")
    name: str
    issuer: str
    issue_date: date
    credential_url: Optional[HttpUrl] = None
    evidence_path: Optional[str] = None

    @field_validator("evidence_path")
    @classmethod
    def check_evidence_or_url(cls, v, info):
        if not v and not info.data.get("credential_url"):
            raise ValueError("Certification must include either credential_url or evidence_path.")
        return v


class MetricItem(BaseModel):
    label: str
    value: str
    verified: bool = True


class ResumeBullet(BaseModel):
    text: str = Field(..., min_length=20, max_length=260)
    tags: List[str] = Field(..., min_length=1)


class ProjectRecord(BaseModel):
    id: str = Field(..., pattern=r"^[a-z0-9_]+$")
    title: str
    domain: str
    status: Literal["completed", "in_progress"]
    start_date: str
    end_date: str
    tools: List[str] = Field(..., min_length=1)
    links: dict[str, HttpUrl]
    problem: str
    methodology: str
    metrics: List[MetricItem] = Field(default_factory=list)
    resume_bullets: List[ResumeBullet] = Field(..., min_length=1)


class SkillItem(BaseModel):
    name: str
    category: str
    proficiency: Literal["beginner", "intermediate", "advanced"]
    last_updated: date
    evidence_refs: List[str] = Field(..., min_length=1)

    @field_validator("evidence_refs")
    @classmethod
    def must_have_evidence(cls, v):
        if not v or all(not ref.strip() for ref in v):
            raise ValueError("Every skill must cite at least one valid evidence_ref.")
        return v