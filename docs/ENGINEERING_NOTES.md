# Engineering Challenges & Solutions

Building a deterministic YAML-to-PDF resume pipeline revealed several non-obvious interactions between Python regex engines, Jinja2 delimiters, and LaTeX font encodings. Below is a log of the core technical bottlenecks encountered and how they were resolved.

## Pipeline Architecture

```mermaid
flowchart LR
    A["YAML Career Data\n(data/*.yaml)"] --> B["Pydantic v2 Schema\n& Referential Validation\n(src/validate.py)"]
    B -->|Pass| C["Single-Pass LaTeX\nCharacter Escaper\n(src/generate.py)"]
    B -->|Fail| E["Build Aborted\n(Validation Errors)"]
    C --> D["Jinja2 Custom Delimiter\nTemplate Renderer\n(templates/master_resume.tex)"]
    D --> F["pdflatex Compiler\n(generated/master_resume.pdf)"]
```

## Technical Bottlenecks & Fixes

### 1. Regex Backreference Double-Escaping (`fact_orders` -> `fact\\_orders`)
* **The Challenge:** Technical domain terms containing underscores (e.g., BigQuery table names like `fact_orders` and `agg_customer_rfm`) must be escaped as `\_` before reaching `pdflatex`, otherwise LaTeX enters math mode and throws a `Missing $ inserted` fatal compilation error. Initial sequential regex substitutions (`r"([{}_#%&$])"` -> `r"\\\1"`) caused Python's `re.sub` to emit double backslashes (`\\_`), which LaTeX interprets as a forced line break followed by an unescaped underscore.
* **The Solution:** Replaced multi-pass regex substitutions in `src/generate.py` with a single-pass compiled character map (`LATEX_ESCAPE_RE`) paired with a dictionary lookup lambda (`LATEX_ESCAPE_MAP`). Each special character is matched once and replaced atomically, eliminating recursive backslash amplification.

### 2. Jinja2 Delimiter Collisions with LaTeX Braces
* **The Challenge:** Standard Jinja2 delimiters (`{{ ... }}` and `{% ... %}`) conflict directly with LaTeX's native curly-brace macro syntax (`\textbf{...}`, `\section{...}`), leading to template parsing errors and unreadable escaping overhead.
* **The Solution:** Configured a custom Jinja2 `Environment` in `render_tex()` using LaTeX-safe macro-style delimiters: `\VAR{...}` for variables, `\BLOCK{...}` for control flow, and `\#{...}` for comments, while setting `autoescape=False` so pre-escaped LaTeX strings pass through untouched.

### 3. Font Encoding & Vertical Pipe Rendering (`|` -> `—`)
* **The Challenge:** Using raw ASCII pipe characters (`|`) to separate degree titles and CGPA metrics (`B.Tech ... | 7.1 CGPA`) rendered as an em-dash (`—`) in the compiled PDF because default LaTeX OT1 font encoding maps ASCII `|` to a horizontal dash glyph.
* **The Solution:** Explicitly replaced raw pipes in template metadata separators with LaTeX's `\textbar` command (`~\textbar~`), ensuring crisp, consistent vertical dividers across PDF viewers without altering global font packages.

### 4. Horizontal Overflow Between Long Tech Stacks and Right-Aligned Dates
* **The Challenge:** Placing long tool lists inline next to project titles inside a two-column `tabularx` header caused wide tool strings (e.g., `Python, SQL, Google Cloud Storage, BigQuery, Apache Airflow, Docker, Looker Studio`) to collide with right-aligned date ranges (`2026-11 -- Present`).
* **The Solution:** Decoupled the project header into a clean two-tier hierarchy: a `tabularx` row reserving the right column strictly for dates, followed by a dedicated, wrapping italicized line for parenthesized tool stacks (`\noindent\textit{\small (...)}`).

---

## Phase 3: CI/CD Automation & Auto-Build Challenges

Automating PDF compilation via GitHub Actions (`.github/workflows/build_resume.yml`) introduced operational edge cases around runner efficiency, commit loops, and concurrent remote pushes.

### 5. Preventing Infinite CI/CD Commit Loops (`github-actions[bot]`)
* **The Challenge:** Configuring the workflow to auto-commit `generated/master_resume.pdf` back to `main` after `pdflatex` compilation risks triggering an infinite recursive loop where each bot commit spawns another workflow run.
* **The Solution:** Implemented dual safeguards in `.github/workflows/build_resume.yml`: appended `[skip ci]` to the automated commit message (`chore(ci): auto-compile master_resume.pdf [skip ci]`) and scoped the `on.push.paths` trigger strictly to source directories (`data/**`, `templates/**`, `src/**`, `tests/**`, `requirements.txt`), excluding `generated/**`.

### 6. Minimizing Ubuntu Runner Overhead for LaTeX (`pdflatex`)
* **The Challenge:** Installing the full `texlive-full` distribution on GitHub-hosted `ubuntu-latest` runners downloads over 4 GB of packages, inflating CI build times by several minutes per push.
* **The Solution:** Installed only the minimal modular TeX Live subset (`texlive-latex-base`, `texlive-latex-recommended`, `texlive-latex-extra`, `texlive-fonts-recommended`) with `--no-install-recommends`, cutting environment provisioning down to ~45 seconds while supporting `tabularx`, `enumitem`, `titlesec`, and `hyperref`.

### 7. Concurrent Remote History Divergence During Bot Auto-Commits
* **The Challenge:** Pushing documentation updates (`README.md`) locally while `github-actions[bot]` simultaneously pushed a newly compiled `generated/master_resume.pdf` to `main` caused a non-fast-forward `fetch first` rejection.
* **The Solution:** Standardized on `git pull --rebase origin main` before pushing concurrent local documentation edits, keeping the `main` commit history linear without redundant merge commits.
