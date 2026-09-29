from __future__ import annotations

import argparse
import html
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)


DEFAULT_CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]


@dataclass
class Experience:
    title: str
    dates: str
    bullets: list[str]


@dataclass
class CvDocument:
    name: str
    contact: list[str]
    target: str
    profile: list[str]
    skills: list[str]
    experiences: list[Experience]
    teaching: list[str]
    education: list[Experience]
    publication: str


def main() -> int:
    parser = argparse.ArgumentParser(description="Render a tailored Markdown CV to styled HTML and PDF.")
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--html-output", type=Path, required=True)
    parser.add_argument("--pdf-output", type=Path, required=True)
    parser.add_argument("--chrome", type=Path)
    args = parser.parse_args()

    cv = parse_cv(args.input.read_text(encoding="utf-8"))
    html_text = render_html(cv)

    args.html_output.parent.mkdir(parents=True, exist_ok=True)
    args.pdf_output.parent.mkdir(parents=True, exist_ok=True)
    args.html_output.write_text(html_text, encoding="utf-8")
    export_pdf(args.html_output, args.pdf_output, args.chrome, cv)

    print(f"Wrote {args.html_output}")
    print(f"Wrote {args.pdf_output}")
    return 0


def parse_cv(markdown: str) -> CvDocument:
    lines = [line.rstrip() for line in markdown.splitlines()]
    name = clean_heading(next(line for line in lines if line.startswith("# ")))
    sections = split_sections(lines)

    contact = []
    for line in lines[lines.index(f"# {name}") + 1 :]:
        if line.startswith("## "):
            break
        if line.strip():
            contact.append(line.strip())

    target = first_non_empty(sections.get("Target Role", []))
    profile = paragraphs(sections.get("Professional Profile", []))
    skills = bullet_items(sections.get("Core Skills", []))
    experiences = parse_experience_section(sections.get("Relevant Experience", []))
    teaching = bullet_items(sections.get("Additional Teaching and Mentoring Evidence", []))
    education = parse_experience_section(sections.get("Education", []))
    publication = " ".join(line.strip() for line in sections.get("Publication", []) if line.strip())

    return CvDocument(
        name=name,
        contact=contact,
        target=target,
        profile=profile,
        skills=skills,
        experiences=experiences,
        teaching=teaching,
        education=education,
        publication=publication,
    )


def split_sections(lines: list[str]) -> dict[str, list[str]]:
    sections: dict[str, list[str]] = {}
    current = ""
    for line in lines:
        if line.startswith("## "):
            current = clean_heading(line)
            sections[current] = []
            continue
        if current:
            sections[current].append(line)
    return sections


def parse_experience_section(lines: list[str]) -> list[Experience]:
    experiences: list[Experience] = []
    title = ""
    dates = ""
    bullets: list[str] = []

    def flush() -> None:
        nonlocal title, dates, bullets
        if title:
            experiences.append(Experience(title=title, dates=dates, bullets=bullets))
        title = ""
        dates = ""
        bullets = []

    for line in lines:
        if line.startswith("### "):
            flush()
            title = clean_heading(line)
            continue
        if not title:
            continue
        if not dates and line.strip():
            dates = line.strip()
            continue
        if line.startswith("- "):
            bullets.append(line[2:].strip())
    flush()
    return experiences


def paragraphs(lines: list[str]) -> list[str]:
    output: list[str] = []
    current: list[str] = []
    for line in lines:
        stripped = line.strip()
        if not stripped:
            if current:
                output.append(" ".join(current))
                current = []
            continue
        current.append(stripped)
    if current:
        output.append(" ".join(current))
    return output


def bullet_items(lines: list[str]) -> list[str]:
    return [line[2:].strip() for line in lines if line.startswith("- ")]


def first_non_empty(lines: list[str]) -> str:
    return next((line.strip() for line in lines if line.strip()), "")


def clean_heading(line: str) -> str:
    return re.sub(r"^#+\s*", "", line).strip()


def md_inline(value: str) -> str:
    escaped = html.escape(value)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<em>\1</em>", escaped)
    return escaped


def render_html(cv: CvDocument) -> str:
    contact = " | ".join(render_contact_item(item) for item in cv.contact)
    summary = " ".join(cv.profile[:2])
    left_skills = cv.skills[:12]
    selected_experiences = cv.experiences[:6]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{html.escape(cv.name)} CV - {html.escape(cv.target)}</title>
  <style>
    @page {{
      size: A4;
      margin: 9mm;
    }}

    * {{
      box-sizing: border-box;
    }}

    body {{
      margin: 0;
      background: #eef2f6;
      color: #111827;
      font-family: Arial, Helvetica, sans-serif;
      font-size: 9.7px;
      line-height: 1.31;
    }}

    .page {{
      width: 210mm;
      min-height: 297mm;
      margin: 0 auto;
      background: #ffffff;
      padding: 9mm;
    }}

    header {{
      border-bottom: 2px solid #1f5f8b;
      padding-bottom: 6px;
      margin-bottom: 7px;
    }}

    h1 {{
      margin: 0;
      font-size: 23px;
      line-height: 1;
      letter-spacing: 0;
    }}

    .target {{
      margin-top: 3px;
      color: #1f5f8b;
      font-size: 12px;
      font-weight: 700;
    }}

    .contact {{
      margin-top: 4px;
      color: #4b5563;
      font-size: 9px;
    }}

    .summary {{
      margin: 6px 0 0;
      max-width: 184mm;
      font-size: 9.7px;
    }}

    .grid {{
      display: grid;
      grid-template-columns: 64mm 1fr;
      gap: 7mm;
      align-items: start;
    }}

    h2 {{
      margin: 0 0 4px;
      color: #1f5f8b;
      font-size: 10px;
      line-height: 1.1;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      border-bottom: 1px solid #d1d5db;
      padding-bottom: 3px;
    }}

    h3 {{
      margin: 0;
      font-size: 10.2px;
      line-height: 1.2;
    }}

    .role-meta {{
      margin-top: 1px;
      color: #4b5563;
      font-size: 8.8px;
      font-weight: 700;
    }}

    section {{
      margin-bottom: 7px;
      break-inside: avoid;
    }}

    ul {{
      margin: 3px 0 0 14px;
      padding: 0;
    }}

    li {{
      margin-bottom: 2px;
    }}

    .skills {{
      display: flex;
      flex-wrap: wrap;
      gap: 3px;
      margin-top: 4px;
    }}

    .skill {{
      border: 1px solid #bfd4ea;
      background: #f1f7fd;
      color: #174466;
      padding: 2px 4px;
      border-radius: 3px;
      font-size: 8.5px;
      font-weight: 700;
    }}

    .item {{
      margin-bottom: 6px;
      break-inside: avoid;
    }}

    .compact-list li {{
      margin-bottom: 1.8px;
    }}

    .note {{
      color: #4b5563;
      font-size: 8.8px;
    }}

    .tagline {{
      margin-top: 4px;
      color: #374151;
      font-weight: 700;
    }}

    .outcome {{
      color: #174466;
      font-weight: 700;
    }}

    @media print {{
      body {{
        background: #ffffff;
      }}

      .page {{
        width: auto;
        min-height: auto;
        padding: 0;
      }}
    }}
  </style>
</head>
<body>
  <main class="page">
    <header>
      <h1>{html.escape(cv.name)}</h1>
      <div class="target">Target CV: {html.escape(cv.target)}</div>
      <div class="contact">{contact}</div>
      <p class="summary">{md_inline(summary)}</p>
    </header>

    <div class="grid">
      <aside>
        <section>
          <h2>Relevant Skills</h2>
          <div class="skills">
            {''.join(f'<span class="skill">{html.escape(skill)}</span>' for skill in left_skills)}
          </div>
        </section>

        <section>
          <h2>Evidence Snapshot</h2>
          <ul class="compact-list">
            <li>53-interview migration evidence base from international fieldwork in Japan.</li>
            <li>11 practitioner interviews plus staff survey and student feedback evidence for Decol Collective.</li>
            <li>70-hour, 12-week CATE evidence project under short delivery windows.</li>
            <li>3 successful community funding applications supported for local youth and cultural activity.</li>
          </ul>
        </section>

        <section>
          <h2>Tools & Languages</h2>
          <ul class="compact-list">
            <li>Excel, SPSS, Python and survey tools.</li>
            <li>Knowledge-base curation and user-facing chatbot validation.</li>
            <li>Fluent English and Mandarin Chinese; intermediate Japanese.</li>
            <li>GDPR, confidentiality, safeguarding and research ethics awareness.</li>
          </ul>
        </section>

        <section>
          <h2>Education</h2>
          {render_compact_items(cv.education)}
        </section>

        <section>
          <h2>Publication</h2>
          <p class="note">{md_inline(cv.publication)}</p>
        </section>
      </aside>

      <div>
        <section>
          <h2>Selected Experience</h2>
          {render_experiences(selected_experiences)}
        </section>

        <section>
          <h2>Teaching & Mentoring Evidence</h2>
          <ul>
            {''.join(f'<li>{md_inline(item)}</li>' for item in cv.teaching[:4])}
          </ul>
          <p class="tagline">Most relevant focus: immigration-adjacent case coordination, stakeholder communication, compliance awareness and cross-cultural guidance.</p>
        </section>
      </div>
    </div>
  </main>
</body>
</html>
"""


def render_contact_item(item: str) -> str:
    if item.startswith("LinkedIn: "):
        url = item.removeprefix("LinkedIn: ").strip()
        return f'LinkedIn: <a href="{html.escape(url)}">{html.escape(url)}</a>'
    if re.fullmatch(r"[\w.+-]+@[\w.-]+\.\w+", item):
        return f'<a href="mailto:{html.escape(item)}">{html.escape(item)}</a>'
    if item.startswith("http://") or item.startswith("https://"):
        return f'<a href="{html.escape(item)}">{html.escape(item)}</a>'
    return html.escape(item)


def render_compact_items(items: list[Experience]) -> str:
    html_items = []
    for item in items:
        html_items.append(
            f"""
            <div class="item">
              <h3>{html.escape(item.title)}</h3>
              <div class="role-meta">{html.escape(item.dates)}</div>
            </div>
            """
        )
    return "\n".join(html_items)


def render_experiences(experiences: list[Experience]) -> str:
    output = []
    for item in experiences:
        output.append(
            f"""
            <div class="item">
              <h3>{html.escape(item.title)}</h3>
              <div class="role-meta">{html.escape(item.dates)}</div>
              <ul>
                {''.join(render_bullet(bullet) for bullet in item.bullets)}
              </ul>
            </div>
            """
        )
    return "\n".join(output)


def render_bullet(bullet: str) -> str:
    class_name = ' class="outcome"' if bullet.startswith("**Quantified outcome:**") else ""
    return f"<li{class_name}>{md_inline(bullet)}</li>"


def find_chrome(explicit: Path | None) -> Path:
    candidates = []
    if explicit:
        candidates.append(explicit)
    candidates.extend(DEFAULT_CHROME_PATHS)
    for name in ("chrome", "msedge", "chromium"):
        resolved = shutil.which(name)
        if resolved:
            candidates.append(Path(resolved))
    for candidate in candidates:
        if candidate.exists():
            return candidate
    raise RuntimeError("Could not find Chrome or Edge for PDF export.")


def export_pdf(html_path: Path, pdf_path: Path, chrome_path: Path | None, cv: CvDocument) -> None:
    chrome = find_chrome(chrome_path)
    with tempfile.TemporaryDirectory(prefix="cv-chrome-") as user_data_dir:
        command = [
            str(chrome),
            "--headless=new",
            "--disable-gpu",
            "--disable-gpu-sandbox",
            "--disable-software-rasterizer",
            "--disable-dev-shm-usage",
            "--no-first-run",
            "--no-default-browser-check",
            "--run-all-compositor-stages-before-draw",
            f"--user-data-dir={user_data_dir}",
            f"--print-to-pdf={pdf_path.resolve()}",
            "--print-to-pdf-no-header",
            html_path.resolve().as_uri(),
        ]
        completed = subprocess.run(command, check=False, capture_output=True, text=True)
        if completed.returncode != 0:
            render_pdf_reportlab(cv, pdf_path)
            return
    if not pdf_path.exists() or pdf_path.stat().st_size == 0:
        render_pdf_reportlab(cv, pdf_path)


def pdf_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "name": ParagraphStyle(
            "name",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=22,
            leading=24,
            textColor=colors.HexColor("#111827"),
            spaceAfter=2,
        ),
        "target": ParagraphStyle(
            "target",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=10.5,
            leading=12,
            textColor=colors.HexColor("#1f5f8b"),
            spaceAfter=2,
        ),
        "contact": ParagraphStyle(
            "contact",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.8,
            leading=9,
            textColor=colors.HexColor("#4b5563"),
            spaceAfter=4,
        ),
        "summary": ParagraphStyle(
            "summary",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8.4,
            leading=10.3,
            textColor=colors.HexColor("#111827"),
            alignment=TA_LEFT,
            spaceAfter=5,
        ),
        "section": ParagraphStyle(
            "section",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8.8,
            leading=10,
            textColor=colors.HexColor("#1f5f8b"),
            spaceBefore=5,
            spaceAfter=2,
        ),
        "role": ParagraphStyle(
            "role",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=9.2,
            leading=10.4,
            textColor=colors.HexColor("#111827"),
            spaceBefore=4,
            spaceAfter=1,
        ),
        "meta": ParagraphStyle(
            "meta",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.4,
            leading=8.5,
            textColor=colors.HexColor("#4b5563"),
            spaceAfter=1.5,
        ),
        "body": ParagraphStyle(
            "body",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.7,
            leading=9.0,
            textColor=colors.HexColor("#111827"),
        ),
        "small": ParagraphStyle(
            "small",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=7.2,
            leading=8.4,
            textColor=colors.HexColor("#111827"),
        ),
        "outcome": ParagraphStyle(
            "outcome",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=7.7,
            leading=9.0,
            textColor=colors.HexColor("#174466"),
        ),
    }


def section_flow(title: str, styles: dict[str, ParagraphStyle]) -> list:
    return [
        Paragraph(title.upper(), styles["section"]),
        HRFlowable(width="100%", thickness=0.45, color=colors.HexColor("#d1d5db"), spaceAfter=2),
    ]


def bullet_flow(items: list[str], style: ParagraphStyle) -> ListFlowable:
    return ListFlowable(
        [ListItem(Paragraph(markup_for_pdf(item), style), leftIndent=8) for item in items],
        bulletType="bullet",
        leftIndent=9,
        bulletFontSize=5.5,
        bulletOffsetY=1.4,
        spaceBefore=1,
        spaceAfter=3,
    )


def markup_for_pdf(value: str) -> str:
    escaped = html.escape(value)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"\*(.+?)\*", r"<i>\1</i>", escaped)
    return escaped


def render_pdf_reportlab(cv: CvDocument, pdf_path: Path) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    styles = pdf_styles()
    document = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=9 * mm,
        leftMargin=9 * mm,
        topMargin=9 * mm,
        bottomMargin=9 * mm,
    )
    story: list = [
        Paragraph(cv.name, styles["name"]),
        Paragraph(f"Target CV: {html.escape(cv.target)}", styles["target"]),
        Paragraph(" | ".join(html.escape(item) for item in cv.contact), styles["contact"]),
        Paragraph(markup_for_pdf(" ".join(cv.profile[:2])), styles["summary"]),
        *section_flow("Relevant Skills", styles),
        bullet_flow(cv.skills, styles["small"]),
        *section_flow("Evidence Snapshot", styles),
        bullet_flow(
            [
                "53-interview migration evidence base from international fieldwork in Japan.",
                "11 practitioner interviews plus staff survey and student feedback evidence for Decol Collective.",
                "70-hour, 12-week CATE evidence project under short delivery windows.",
                "3 successful community funding applications supported for local youth and cultural activity.",
            ],
            styles["small"],
        ),
        *section_flow("Selected Experience", styles),
    ]

    for experience in cv.experiences[:6]:
        story.extend(
            [
                Paragraph(html.escape(experience.title), styles["role"]),
                Paragraph(html.escape(experience.dates), styles["meta"]),
            ]
        )
        normal_bullets = [bullet for bullet in experience.bullets if not bullet.startswith("**Quantified outcome:**")]
        outcome_bullets = [bullet for bullet in experience.bullets if bullet.startswith("**Quantified outcome:**")]
        if normal_bullets:
            story.append(bullet_flow(normal_bullets, styles["body"]))
        for bullet in outcome_bullets:
            story.append(Paragraph(markup_for_pdf(bullet), styles["outcome"]))
            story.append(Spacer(1, 1.5 * mm))

    story.extend(
        [
            *section_flow("Teaching & Mentoring Evidence", styles),
            bullet_flow(cv.teaching[:4], styles["body"]),
            *section_flow("Education", styles),
        ]
    )
    for item in cv.education:
        story.append(Paragraph(html.escape(item.title), styles["role"]))
        story.append(Paragraph(html.escape(item.dates), styles["meta"]))

    story.extend(
        [
            *section_flow("Publication", styles),
            Paragraph(markup_for_pdf(cv.publication), styles["small"]),
        ]
    )
    document.build(story)


if __name__ == "__main__":
    raise SystemExit(main())
