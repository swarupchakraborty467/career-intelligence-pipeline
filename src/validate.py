import sys
from pathlib import Path
import yaml
from pydantic import ValidationError
try:
    from src.schemas import (
        CertificationItem,
        EducationItem,
        Profile,
        ProjectRecord,
        SkillItem,
    )
except ImportError:
    from schemas import (
        CertificationItem,
        EducationItem,
        Profile,
        ProjectRecord,
        SkillItem,
    )

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"


def load_yaml(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing required data file: {path}")
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def validate_database() -> list[str]:
    errors: list[str] = []
    valid_evidence_ids: set[str] = set()

    # 1. Validate Profile
    try:
        Profile(**load_yaml(DATA_DIR / "profile.yaml"))
    except (FileNotFoundError, ValidationError) as e:
        errors.append(f"[profile.yaml] {e}")

    # 2. Validate Education
    try:
        edu_data = load_yaml(DATA_DIR / "education.yaml").get("education", [])
        for item in edu_data:
            edu = EducationItem(**item)
            if edu.id in valid_evidence_ids:
                errors.append(f"[education.yaml] Duplicate ID: {edu.id}")
            valid_evidence_ids.add(edu.id)
    except (FileNotFoundError, ValidationError) as e:
        errors.append(f"[education.yaml] {e}")

    # 3. Validate Certifications & Local Evidence Paths
    try:
        cert_data = load_yaml(DATA_DIR / "certifications.yaml").get("certifications", [])
        for item in cert_data:
            cert = CertificationItem(**item)
            if cert.id in valid_evidence_ids:
                errors.append(f"[certifications.yaml] Duplicate ID: {cert.id}")
            valid_evidence_ids.add(cert.id)

            if cert.evidence_path:
                local_file = ROOT_DIR / cert.evidence_path
                if not local_file.exists():
                    errors.append(
                        f"[certifications.yaml] Broken evidence_path for '{cert.id}': {cert.evidence_path}"
                    )
    except (FileNotFoundError, ValidationError) as e:
        errors.append(f"[certifications.yaml] {e}")

    # 4. Validate Projects
    projects_dir = DATA_DIR / "projects"
    if not projects_dir.exists():
        errors.append("Missing data/projects/ directory.")
    else:
        for proj_file in sorted(projects_dir.glob("*.yaml")):
            try:
                proj = ProjectRecord(**load_yaml(proj_file))
                if proj.id in valid_evidence_ids:
                    errors.append(f"[{proj_file.name}] Duplicate ID: {proj.id}")
                valid_evidence_ids.add(proj.id)
            except ValidationError as e:
                errors.append(f"[{proj_file.name}] {e}")

    # 5. Validate Skills & Referential Integrity
    try:
        skills_data = load_yaml(DATA_DIR / "skills.yaml").get("skills", [])
        seen_skills: set[str] = set()
        for item in skills_data:
            skill = SkillItem(**item)
            norm_name = skill.name.strip().lower()
            if norm_name in seen_skills:
                errors.append(f"[skills.yaml] Duplicate skill entry: {skill.name}")
            seen_skills.add(norm_name)

            for ref in skill.evidence_refs:
                if ref not in valid_evidence_ids:
                    errors.append(
                        f"[skills.yaml] Skill '{skill.name}' cites unknown evidence_ref '{ref}'"
                    )
    except (FileNotFoundError, ValidationError) as e:
        errors.append(f"[skills.yaml] {e}")

    return errors


if __name__ == "__main__":
    validation_errors = validate_database()
    if validation_errors:
        print("VALIDATION FAILED:")
        for err in validation_errors:
            print(f"  - {err}")
        sys.exit(1)
    print("VALIDATION PASSED: All career records and evidence links are verified.")