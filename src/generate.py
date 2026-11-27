import re
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path
from jinja2 import Environment, FileSystemLoader

try:
    from src.validate import DATA_DIR, ROOT_DIR, load_yaml, validate_database
except ImportError:
    from validate import DATA_DIR, ROOT_DIR, load_yaml, validate_database

TEMPLATES_DIR = ROOT_DIR / "templates"
GENERATED_DIR = ROOT_DIR / "generated"

LATEX_ESCAPE_MAP = {
    "\\": r"\textbackslash{}",
    "{": r"\{",
    "}": r"\}",
    "_": r"\_",
    "#": r"\#",
    "%": r"\%",
    "&": r"\&",
    "$": r"\$",
    "~": r"\~{}",
    "^": r"\^{}",
}
LATEX_ESCAPE_RE = re.compile("|".join(re.escape(k) for k in LATEX_ESCAPE_MAP))


def escape_latex(value):
    """Recursively escape LaTeX special characters in strings, lists, and dict values."""
    if isinstance(value, str):
        return LATEX_ESCAPE_RE.sub(lambda m: LATEX_ESCAPE_MAP[m.group(0)], value.strip())
    if isinstance(value, list):
        return [escape_latex(item) for item in value]
    if isinstance(value, dict):
        return {k: escape_latex(v) for k, v in value.items()}
    return value


def build_context() -> dict:
    """Load validated YAML records and structure them for the LaTeX template."""
    profile = load_yaml(DATA_DIR / "profile.yaml")
    education = load_yaml(DATA_DIR / "education.yaml").get("education", [])
    certifications = load_yaml(DATA_DIR / "certifications.yaml").get("certifications", [])
    experience = load_yaml(DATA_DIR / "experience.yaml").get("experience", [])
    skills = load_yaml(DATA_DIR / "skills.yaml").get("skills", [])

    projects = []
    for proj_file in sorted((DATA_DIR / "projects").glob("*.yaml")):
        projects.append(load_yaml(proj_file))

    projects.sort(key=lambda p: str(p.get("end_date", "")), reverse=True)

    # Escape category keys explicitly (e.g., "Languages & Querying" -> "Languages \& Querying")
    skills_by_category: dict[str, list[str]] = defaultdict(list)
    for skill in skills:
        escaped_cat = escape_latex(skill["category"])
        skills_by_category[escaped_cat].append(skill["name"])

    raw_context = {
        "profile": profile,
        "education": education,
        "certifications": certifications,
        "experience": experience,
        "projects": projects,
        "skills_by_category": dict(skills_by_category),
    }
    return escape_latex(raw_context)


def render_tex(template_name: str, output_tex_path: Path, context: dict) -> None:
    env = Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        block_start_string=r"\BLOCK{",
        block_end_string="}",
        variable_start_string=r"\VAR{",
        variable_end_string="}",
        comment_start_string=r"\#{",
        comment_end_string="}",
        line_statement_prefix="%%",
        line_comment_prefix="%#",
        trim_blocks=True,
        lstrip_blocks=True,
        autoescape=False,
    )
    template = env.get_template(template_name)
    rendered = template.render(**context)
    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    output_tex_path.write_text(rendered, encoding="utf-8")


def compile_pdf(tex_path: Path) -> bool:
    if shutil.which("pdflatex") is None:
        print(
            "WARNING: 'pdflatex' not found in PATH. "
            f"LaTeX source was written to {tex_path}, but PDF compilation was skipped."
        )
        return False

    cmd = [
        "pdflatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        "-output-directory",
        str(GENERATED_DIR),
        str(tex_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("PDF COMPILATION FAILED:")
        print(result.stdout[-1500:])
        return False

    for ext in (".aux", ".log", ".out"):
        aux_file = GENERATED_DIR / f"{tex_path.stem}{ext}"
        if aux_file.exists():
            aux_file.unlink()

    return True


def main() -> None:
    errors = validate_database()
    if errors:
        print("BUILD ABORTED: Career database failed validation:")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)

    context = build_context()
    tex_output = GENERATED_DIR / "master_resume.tex"
    render_tex("master_resume.tex", tex_output, context)
    print(f"Generated LaTeX source: {tex_output}")

    if compile_pdf(tex_output):
        print(f"SUCCESS: Compiled PDF resume at {GENERATED_DIR / 'master_resume.pdf'}")


if __name__ == "__main__":
    main()