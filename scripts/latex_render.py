"""Native Markdown-to-LaTeX rendering helpers for SART."""

from __future__ import annotations

import json
import re
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROFILE_PATH = ROOT / "shared" / "templates" / "latex" / "profiles.json"


def latex_escape(text: str) -> str:
    replacements = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(replacements.get(char, char) for char in text)


def load_profiles(path: Path = PROFILE_PATH) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))["profiles"]


def parse_frontmatter(markdown: str) -> tuple[dict, str]:
    if not markdown.startswith("---\n"):
        return {}, markdown
    end = markdown.find("\n---\n", 4)
    if end < 0:
        return {}, markdown
    metadata: dict[str, object] = {}
    for line in markdown[4:end].splitlines():
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        value = value.strip().strip('"\'')
        if key.strip() in {"authors", "keywords"}:
            metadata[key.strip()] = [item.strip() for item in value.strip("[]").split(",") if item.strip()]
        else:
            metadata[key.strip()] = value
    return metadata, markdown[end + 5:]


def protect(text: str, pattern: str, renderer, protected: list[str]) -> str:
    def replace(match):
        token = f"ZZSAFETOKEN{len(protected)}ZZ"
        protected.append(renderer(match))
        return token
    return re.sub(pattern, replace, text)


def inline_latex(text: str) -> str:
    protected: list[str] = []
    text = protect(text, r"`([^`]+)`", lambda m: r"\texttt{" + latex_escape(m.group(1)) + "}", protected)
    text = protect(text, r"\$([^$]+)\$", lambda m: "$" + m.group(1) + "$", protected)
    text = protect(text, r"\[([^\]]+)\]\(([^)]+)\)", lambda m: r"\href{" + latex_escape(m.group(2)) + "}{" + inline_latex(m.group(1)) + "}", protected)
    text = protect(text, r"\[((?:@[^\]]+))\]", lambda m: r"\cite{" + ",".join(re.findall(r"@([A-Za-z0-9_.:-]+)", m.group(1))) + "}", protected)
    text = protect(text, r"\*\*([^*]+)\*\*", lambda m: r"\textbf{" + inline_latex(m.group(1)) + "}", protected)
    text = protect(text, r"(?<!\*)\*([^*]+)\*(?!\*)", lambda m: r"\emph{" + inline_latex(m.group(1)) + "}", protected)
    text = latex_escape(text)
    for index, value in enumerate(protected):
        text = text.replace(f"ZZSAFETOKEN{index}ZZ", value)
    return text


def table_to_latex(lines: list[str]) -> str:
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    if len(rows) > 1 and all(re.fullmatch(r":?-{3,}:?", cell.replace(" ", "")) for cell in rows[1]):
        rows.pop(1)
    columns = max(len(row) for row in rows)
    spec = "@{}" + "X" * columns + "@{}"
    output = [r"\begin{table}[htbp]", r"\centering", r"\begin{tabularx}{\linewidth}{" + spec + "}", r"\toprule"]
    for index, row in enumerate(rows):
        padded = row + [""] * (columns - len(row))
        output.append(" & ".join(inline_latex(cell) for cell in padded) + r" \\")
        if index == 0:
            output.append(r"\midrule")
    output.extend([r"\bottomrule", r"\end{tabularx}", r"\end{table}"])
    return "\n".join(output)


def markdown_body(markdown: str) -> str:
    lines = markdown.splitlines()
    output: list[str] = []
    paragraph: list[str] = []
    list_kind = ""

    def flush_paragraph():
        if paragraph:
            output.append(inline_latex(" ".join(part.strip() for part in paragraph)))
            output.append("")
            paragraph.clear()

    def close_list():
        nonlocal list_kind
        if list_kind:
            output.append(r"\end{" + list_kind + "}")
            list_kind = ""

    index = 0
    while index < len(lines):
        line = lines[index]
        if line.startswith("```"):
            flush_paragraph(); close_list()
            language = line[3:].strip()
            code = []
            index += 1
            while index < len(lines) and not lines[index].startswith("```"):
                code.append(lines[index]); index += 1
            output.extend([f"% code-language: {language}" if language else "% code", r"\begin{verbatim}", *code, r"\end{verbatim}"])
        elif line.strip() == "$$":
            flush_paragraph(); close_list(); math_lines = []; index += 1
            while index < len(lines) and lines[index].strip() != "$$":
                math_lines.append(lines[index]); index += 1
            output.extend([r"\[", *math_lines, r"\]"])
        elif line.lstrip().startswith("|"):
            flush_paragraph(); close_list(); table = []
            while index < len(lines) and lines[index].lstrip().startswith("|"):
                table.append(lines[index]); index += 1
            output.append(table_to_latex(table)); index -= 1
        elif re.match(r"^#{1,4} ", line):
            flush_paragraph(); close_list(); level = len(line) - len(line.lstrip("#")); title = line[level + 1:]
            command = {1: "section", 2: "subsection", 3: "subsubsection", 4: "paragraph"}[level]
            output.append(f"\\{command}{{{inline_latex(title)}}}")
        elif re.match(r"^\s*[-*+] ", line):
            flush_paragraph()
            if list_kind != "itemize":
                close_list(); list_kind = "itemize"; output.append(r"\begin{itemize}")
            output.append(r"\item " + inline_latex(re.sub(r"^\s*[-*+] ", "", line)))
        elif re.match(r"^\s*\d+[.)] ", line):
            flush_paragraph()
            if list_kind != "enumerate":
                close_list(); list_kind = "enumerate"; output.append(r"\begin{enumerate}")
            output.append(r"\item " + inline_latex(re.sub(r"^\s*\d+[.)] ", "", line)))
        elif line.startswith("> "):
            flush_paragraph(); close_list(); output.extend([r"\begin{quote}", inline_latex(line[2:]), r"\end{quote}"])
        elif not line.strip():
            flush_paragraph(); close_list()
        else:
            paragraph.append(line)
        index += 1
    flush_paragraph(); close_list()
    return "\n".join(output)


def render(markdown: str, profile_name: str = "article", title: str = "", authors: list[str] | None = None, abstract: str = "", keywords: list[str] | None = None, bibliography: str = "", bibliography_engine: str = "", citation_style: str = "") -> tuple[str, dict]:
    frontmatter, body_markdown = parse_frontmatter(markdown)
    profiles = load_profiles()
    if profile_name not in profiles:
        raise ValueError(f"Unknown LaTeX profile: {profile_name}")
    profile = profiles[profile_name]
    title = title or str(frontmatter.get("title", "Untitled manuscript"))
    authors = authors or list(frontmatter.get("authors", []))
    keywords = keywords or list(frontmatter.get("keywords", []))
    abstract = abstract or str(frontmatter.get("abstract", ""))
    bibliography_engine = bibliography_engine or profile["bibliography_engine"]
    citation_style = citation_style or profile["citation_style"]
    options = ",".join(profile.get("options", []))
    documentclass = f"\\documentclass[{options}]{{{profile['documentclass']}}}" if options else f"\\documentclass{{{profile['documentclass']}}}"
    packages = [r"\usepackage{graphicx}", r"\usepackage{booktabs}", r"\usepackage{tabularx}", r"\usepackage{array}", r"\usepackage{amsmath,amssymb}", r"\usepackage{hyperref}", r"\usepackage{xurl}", r"\usepackage{microtype}"]
    if profile_name == "article":
        packages.insert(0, r"\usepackage[margin=1in]{geometry}")
    bib_preamble = bib_end = ""
    if bibliography:
        bib_path = bibliography.replace("\\", "/")
        if bibliography_engine == "biber":
            bib_preamble = f"\\usepackage[backend=biber,style={citation_style}]{{biblatex}}\n\\addbibresource{{{bib_path}}}"
            bib_end = r"\printbibliography"
        else:
            bib_end = f"\\bibliographystyle{{{citation_style}}}\n\\bibliography{{{str(Path(bib_path).with_suffix(''))}}}"
    author_text = r" \and ".join(inline_latex(author) for author in authors) if authors else ""
    metadata = [f"\\title{{{inline_latex(title)}}}", f"\\author{{{author_text}}}", r"\date{}"]
    front = [documentclass, *packages, bib_preamble, *metadata, r"\begin{document}", r"\maketitle"]
    if abstract:
        front.extend([r"\begin{abstract}", inline_latex(abstract), r"\end{abstract}"])
    if keywords:
        front.append(r"\noindent\textbf{Keywords:} " + ", ".join(inline_latex(value) for value in keywords))
    tex = "\n".join(item for item in front if item) + "\n" + markdown_body(body_markdown) + "\n" + bib_end + "\n\\end{document}\n"
    settings = {"profile": profile_name, "documentclass": profile["documentclass"], "bibliography_engine": bibliography_engine, "citation_style": citation_style, "title": title, "authors": authors, "keywords": keywords}
    return tex, settings
