from src.generate import build_context, escape_latex, render_tex


def test_escape_latex_special_chars():
    raw = "Built SQL & Python ETL (65% faster) using fact_orders #1"
    escaped = escape_latex(raw)
    assert r"\&" in escaped
    assert r"\%" in escaped
    assert r"\_" in escaped
    assert r"\#" in escaped


def test_master_resume_tex_renders(tmp_path):
    context = build_context()
    out_tex = tmp_path / "test_resume.tex"
    render_tex("master_resume.tex", out_tex, context)
    content = out_tex.read_text(encoding="utf-8")
    assert r"\begin{document}" in content
    assert r"\end{document}" in content
    assert context["profile"]["name"] in content