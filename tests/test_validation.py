import pytest
from pydantic import ValidationError
from src.schemas import SkillItem


def test_skill_requires_evidence():
    with pytest.raises(ValidationError):
        SkillItem(
            name="Kubernetes",
            category="DevOps",
            proficiency="beginner",
            last_updated="2026-11-25",
            evidence_refs=[],
        )


def test_valid_skill_passes():
    skill = SkillItem(
        name="SQL",
        category="Languages",
        proficiency="intermediate",
        last_updated="2026-11-25",
        evidence_refs=["ecommerce_gcp_airflow_pipeline"],
    )
    assert skill.name == "SQL"