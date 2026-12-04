# Career Intelligence & Resume Automation Pipeline

![Build & Validate Career Resume](https://github.com/swarupchakraborty467/career-intelligence-pipeline/actions/workflows/build_resume.yml/badge.svg)

A structured, data-driven "Living Resume" system that treats career management as a data engineering and CI/CD workflow. Instead of manually editing static documents for every job application, verified skills, projects, certifications, and metrics are maintained in a relational YAML database and compiled automatically into ATS-friendly PDF resumes.

## Core Architecture
- **Career Master Database (`data/`):** Relational YAML schemas storing profile details, education, certifications, projects, and evidence-backed skills.
- **Validation Engine (`src/`):** Pydantic v2 models and referential integrity checks ensuring every skill cites verified project or certification evidence before builds run.
- **Automated Resume Engine (`templates/` & `generated/`):** Jinja2 + LaTeX pipeline generating clean, version-controlled Master and role-targeted resumes.
- **CI/CD Automation (`.github/workflows/`):** Automated testing (`pytest`), schema gating, and PDF compilation triggered via GitHub Actions.
- **Career Analytics & JD Tailoring:** Keyword-coverage scoring, skill-gap identification, and evidence-grounded bullet prioritization.

## Engineering Challenges & Solutions

For a deep dive into the Python regex escaping, Jinja2 delimiter configuration, and LaTeX typesetting issues solved while building this pipeline, see [Engineering Challenges & Solutions](docs/ENGINEERING_NOTES.md).
