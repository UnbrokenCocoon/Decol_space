from __future__ import annotations

import argparse
import csv
import hashlib
import re
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable
from xml.etree import ElementTree as ET
from zipfile import ZipFile

try:
    from docx import Document
except ImportError:  # pragma: no cover - handled by runtime error in parse_docx
    Document = None

try:
    from pdfminer.high_level import extract_text
except ImportError:  # pragma: no cover - PDF files are skipped with a warning
    extract_text = None


ACTION_VERBS = [
    "adapted",
    "analysed",
    "built",
    "collaborated",
    "collected",
    "communicated",
    "coordinated",
    "created",
    "delivered",
    "designed",
    "developed",
    "engaged",
    "evaluated",
    "facilitated",
    "gathered",
    "guided",
    "helped",
    "implemented",
    "improved",
    "led",
    "managed",
    "mentored",
    "organised",
    "planned",
    "presented",
    "processed",
    "researched",
    "supported",
    "taught",
    "tested",
    "translated",
    "worked",
    "won",
]

TASK_MARKERS = [
    "aim",
    "challenge",
    "needed",
    "required",
    "responsible",
    "task",
    "to ensure",
    "to help",
    "to improve",
    "to support",
]

RESULT_MARKERS = [
    "achieved",
    "as a result",
    "built confidence",
    "enabled",
    "helped",
    "impact",
    "improved",
    "increased",
    "highlight",
    "led to",
    "outcome",
    "result",
    "so that",
    "successful",
    "therefore",
    "win",
    "won",
]

SKILL_PATTERNS = {
    "stakeholder management": ["stakeholder", "parents", "teachers", "staff", "volunteers", "partners"],
    "research": ["research", "interview", "survey", "evidence", "literature", "findings"],
    "data analysis": ["data", "analysis", "analysed", "feedback", "assessment", "metrics"],
    "teaching": ["teaching", "seminar", "classroom", "pupil", "student", "lesson", "tutor"],
    "mentoring": ["mentor", "mentored", "guidance", "poster competition"],
    "inclusive practice": ["inclusive", "refugee", "migrant", "eal", "sen", "diverse"],
    "communication": ["communicat", "present", "explain", "discussion", "bilingual", "mandarin"],
    "digital tools": ["chatbot", "website", "technology", "online", "database", "knowledge base"],
    "safeguarding": ["safeguarding", "dbs", "children"],
}


@dataclass(frozen=True)
class ParsedDocument:
    source_file: str
    source_path: Path
    sha256: str
    raw_text: str
    parser: str
    warnings: list[str]


@dataclass(frozen=True)
class StarCandidate:
    source_file: str
    evidence_text: str
    situation: str
    task: str
    action: str
    result: str
    skills: list[str]
    score: float
    confidence: float
    review_notes: str


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Parse personal-experience documents into SQLite STAR candidate fields."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=Path(r"C:\Users\Thoma\Documents\Jobs\personal_experience"),
        help="Folder containing Word/PDF/Markdown personal experience sources.",
    )
    parser.add_argument(
        "--extra-source",
        type=Path,
        action="append",
        default=[],
        help="Additional Word/PDF/Markdown/TXT source file to ingest. May be supplied more than once.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=Path(r"C:\Users\Thoma\Documents\Jobs\job_adverts.db"),
        help="SQLite database to update.",
    )
    parser.add_argument(
        "--report",
        type=Path,
        default=Path("reports/star-candidate-review.md"),
        help="Markdown review report to write.",
    )
    parser.add_argument(
        "--csv",
        type=Path,
        default=Path("reports/star-candidate-review.csv"),
        help="CSV review export to write.",
    )
    parser.add_argument("--min-score", type=float, default=0.42)
    args = parser.parse_args()

    paths = source_paths(args.input_dir) + [path for path in args.extra_source if path.exists()]
    docs = [parse_document(path) for path in dedupe_paths(paths)]
    candidates = [
        candidate
        for document in docs
        for candidate in extract_star_candidates(document)
        if candidate.score >= args.min_score
    ]
    candidates.sort(key=lambda item: (item.score, item.confidence), reverse=True)

    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.csv.parent.mkdir(parents=True, exist_ok=True)
    initialise_db(args.db)
    ingest(args.db, docs, candidates)
    write_markdown_report(args.report, docs, candidates)
    write_csv(args.csv, candidates)

    print(f"Parsed {len(docs)} personal experience source files")
    print(f"Loaded {len(candidates)} STAR candidates into {args.db}")
    print(f"Wrote {args.report}")
    print(f"Wrote {args.csv}")
    return 0


def source_paths(input_dir: Path) -> list[Path]:
    supported = {".docx", ".pdf", ".md", ".txt"}
    return sorted(path for path in input_dir.iterdir() if path.is_file() and path.suffix.lower() in supported)


def dedupe_paths(paths: list[Path]) -> list[Path]:
    seen: set[Path] = set()
    output: list[Path] = []
    for path in paths:
        resolved = path.resolve()
        if resolved in seen:
            continue
        seen.add(resolved)
        output.append(path)
    return output


def parse_document(path: Path) -> ParsedDocument:
    warnings: list[str] = []
    suffix = path.suffix.lower()
    if suffix == ".docx":
        raw_text = parse_docx(path, warnings)
        parser = "python-docx+xml-fallback"
    elif suffix == ".pdf":
        raw_text = parse_pdf(path, warnings)
        parser = "pdfminer.six"
    else:
        raw_text = path.read_text(encoding="utf-8", errors="replace")
        parser = "plain-text"
    return ParsedDocument(
        source_file=path.name,
        source_path=path,
        sha256=hash_file(path),
        raw_text=normalise_text(raw_text),
        parser=parser,
        warnings=warnings,
    )


def parse_docx(path: Path, warnings: list[str]) -> str:
    blocks: list[str] = []
    if Document is not None:
        document = Document(str(path))
        blocks.extend(paragraph.text for paragraph in document.paragraphs if paragraph.text.strip())
        for table in document.tables:
            for row in table.rows:
                cells = [cell.text for cell in row.cells if cell.text.strip()]
                if cells:
                    blocks.append(" | ".join(cells))
    else:
        warnings.append("python-docx is not installed; used XML fallback only.")

    if len(blocks) < 3:
        blocks = parse_docx_xml(path)
        warnings.append("DOCX text was sparse; used XML fallback.")
    return "\n\n".join(blocks)


def parse_docx_xml(path: Path) -> list[str]:
    with ZipFile(path) as archive:
        root = ET.fromstring(archive.read("word/document.xml"))
    namespace = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    blocks: list[str] = []
    for paragraph in root.iter(f"{{{namespace}}}p"):
        texts = [
            node.text
            for node in paragraph.iter(f"{{{namespace}}}t")
            if node.text and node.text.strip()
        ]
        if texts:
            blocks.append(" ".join(" ".join(texts).split()))
    return blocks


def parse_pdf(path: Path, warnings: list[str]) -> str:
    if extract_text is None:
        warnings.append("pdfminer.six is not installed; PDF was skipped.")
        return ""
    return extract_text(str(path)) or ""


def extract_star_candidates(document: ParsedDocument) -> list[StarCandidate]:
    chunks = split_candidate_chunks(document.raw_text)
    candidates: list[StarCandidate] = []
    for chunk in chunks:
        cleaned = redact_personal_data(chunk)
        if len(cleaned) < 180 or not has_action_signal(cleaned):
            continue
        sentences = split_sentences(cleaned)
        if len(sentences) < 2:
            continue

        situation = find_situation(sentences, document.source_file)
        task = find_marker_sentence(sentences, TASK_MARKERS) or infer_task(sentences)
        action = " ".join(action_sentences(sentences)[:3])
        result = find_marker_sentence(sentences, RESULT_MARKERS)
        skills = infer_skills(cleaned)
        score, notes = score_candidate(document.source_file, cleaned, action, result, skills)
        confidence = min(0.9, round(0.45 + score * 0.45, 2))
        candidates.append(
            StarCandidate(
                source_file=document.source_file,
                evidence_text=cleaned,
                situation=situation,
                task=task,
                action=action or cleaned,
                result=result or "Result not explicit in source; needs follow-up detail before interview use.",
                skills=skills,
                score=score,
                confidence=confidence,
                review_notes="; ".join(notes),
            )
        )
    if not candidates and len(document.raw_text) >= 80:
        candidates.extend(extract_short_outcome_candidates(document))
    return dedupe_candidates(candidates)


def extract_short_outcome_candidates(document: ParsedDocument) -> list[StarCandidate]:
    lines = [
        redact_personal_data(line)
        for line in document.raw_text.splitlines()
        if len(redact_personal_data(line)) >= 35
    ]
    if not lines:
        return []
    evidence = " ".join(lines)
    skills = infer_skills(evidence)
    result_lines = [line for line in lines if find_marker_sentence([line], RESULT_MARKERS)]
    result = " ".join(result_lines) if result_lines else lines[-1]
    action_lines = action_sentences(lines)
    action = " ".join(action_lines) if action_lines else evidence
    notes = ["short outcome-note source; convert into a fuller STAR answer before external use"]
    if re.search(r"(?<!9)1% of students", evidence):
        notes.append("possible typo: verify whether this should be 100%, 91%, or another figure")
    return [
        StarCandidate(
            source_file=document.source_file,
            evidence_text=evidence,
            situation=f"Evidence drawn from {document.source_file}.",
            task="Use tutoring and seminar feedback to show teaching impact, communication and learner engagement.",
            action=action,
            result=result,
            skills=skills,
            score=0.72 if skills else 0.58,
            confidence=0.72,
            review_notes="; ".join(notes),
        )
    ]


def split_candidate_chunks(text: str) -> list[str]:
    blocks = [block.strip() for block in re.split(r"\n\s*\n+", text) if block.strip()]
    chunks: list[str] = []
    current: list[str] = []
    current_len = 0
    for block in blocks:
        block_len = len(block)
        if current and current_len + block_len > 1100:
            chunks.append(" ".join(current))
            current = []
            current_len = 0
        current.append(block)
        current_len += block_len
        if current_len >= 360 and (ends_like_sentence(block) or current_len > 1100):
            chunks.append(" ".join(current))
            current = []
            current_len = 0
    if current:
        chunks.append(" ".join(current))
    return chunks


def ends_like_sentence(text: str) -> bool:
    return bool(re.search(r"[.!?。！？]\s*$", text))


def split_sentences(text: str) -> list[str]:
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", text)
        if len(sentence.strip()) > 20
    ]


def find_situation(sentences: list[str], source_file: str) -> str:
    for sentence in sentences[:3]:
        if re.search(r"\b(while|when|during|at|in my role|as a|as an|through)\b", sentence, flags=re.I):
            return sentence
    return f"Evidence drawn from {source_file}."


def find_marker_sentence(sentences: list[str], markers: Iterable[str]) -> str:
    for sentence in sentences:
        lowered = sentence.lower()
        if any(marker in lowered for marker in markers):
            return sentence
    return ""


def infer_task(sentences: list[str]) -> str:
    for sentence in sentences:
        if re.search(r"\b(support|help|develop|improve|ensure|provide|deliver)\b", sentence, flags=re.I):
            return sentence
    return sentences[0]


def action_sentences(sentences: list[str]) -> list[str]:
    output = []
    for sentence in sentences:
        lowered = sentence.lower()
        if any(re.search(rf"\b{re.escape(verb)}\b", lowered) for verb in ACTION_VERBS):
            output.append(sentence)
    return output


def has_action_signal(text: str) -> bool:
    lowered = text.lower()
    return any(re.search(rf"\b{re.escape(verb)}\b", lowered) for verb in ACTION_VERBS)


def infer_skills(text: str) -> list[str]:
    lowered = text.lower()
    return sorted(
        skill
        for skill, patterns in SKILL_PATTERNS.items()
        if any(pattern in lowered for pattern in patterns)
    )


def score_candidate(source_file: str, text: str, action: str, result: str, skills: list[str]) -> tuple[float, list[str]]:
    notes: list[str] = []
    score = 0.0
    lowered = text.lower()
    if "cover letter" in source_file.lower() or "personal statement" in source_file.lower():
        score += 0.12
        notes.append("strong source type for application language")
    if action:
        score += 0.28
    else:
        notes.append("needs clearer action")
    if result:
        score += 0.22
    else:
        notes.append("result needs strengthening")
    if len(skills) >= 2:
        score += 0.14
    elif skills:
        score += 0.08
    if re.search(r"\b\d{4}\b|\b\d+%|\b\d+\s+(children|students|pupils|interviews|sessions|people)\b", lowered):
        score += 0.1
    else:
        notes.append("could use a number, date, or scale marker")
    if 260 <= len(text) <= 950:
        score += 0.08
    if re.search(r"\b(refugee|migrant|teaching|research|data|stakeholder|student|pupil|community)\b", lowered):
        score += 0.06
    if re.search(r"\b(question|short answer|tell us about)\b", lowered):
        score -= 0.16
        notes.append("remove application-question prompt before final STAR use")
    if "when you turned research findings" in lowered or re.search(r"[\u4e00-\u9fff]", text):
        score -= 0.16
        notes.append("remove pasted prompt notes before final STAR use")
    if not ends_like_sentence(text):
        score -= 0.12
        notes.append("source chunk appears incomplete")
    if not notes:
        notes.append("good candidate for STAR development")
    return round(max(0.0, min(score, 1.0)), 2), notes


def dedupe_candidates(candidates: list[StarCandidate]) -> list[StarCandidate]:
    seen: set[str] = set()
    output: list[StarCandidate] = []
    for candidate in candidates:
        key = re.sub(r"\W+", " ", candidate.evidence_text.lower())[:260]
        if key in seen:
            continue
        seen.add(key)
        output.append(candidate)
    return output


def initialise_db(db_path: Path) -> None:
    with sqlite3.connect(db_path) as con:
        con.execute("PRAGMA foreign_keys = ON")
        con.executescript(
            """
            CREATE TABLE IF NOT EXISTS star_source_documents (
                id INTEGER PRIMARY KEY,
                source_file TEXT NOT NULL UNIQUE,
                source_path TEXT NOT NULL,
                sha256 TEXT NOT NULL,
                parser TEXT NOT NULL,
                raw_text TEXT NOT NULL,
                warnings_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS star_candidate_examples (
                id INTEGER PRIMARY KEY,
                source_document_id INTEGER NOT NULL REFERENCES star_source_documents(id) ON DELETE CASCADE,
                evidence_text TEXT NOT NULL,
                situation TEXT NOT NULL,
                task TEXT NOT NULL,
                action TEXT NOT NULL,
                result TEXT NOT NULL,
                skills_json TEXT NOT NULL,
                score REAL NOT NULL,
                confidence REAL NOT NULL,
                review_notes TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(source_document_id, evidence_text)
            );
            """
        )


def ingest(db_path: Path, docs: list[ParsedDocument], candidates: list[StarCandidate]) -> None:
    created_at = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(db_path) as con:
        con.execute("PRAGMA foreign_keys = ON")
        con.execute("DELETE FROM star_candidate_examples")
        con.execute("DELETE FROM star_source_documents")
        source_ids: dict[str, int] = {}
        for doc in docs:
            cursor = con.execute(
                """
                INSERT INTO star_source_documents
                    (source_file, source_path, sha256, parser, raw_text, warnings_json, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    doc.source_file,
                    str(doc.source_path),
                    doc.sha256,
                    doc.parser,
                    doc.raw_text,
                    "\n".join(doc.warnings),
                    created_at,
                ),
            )
            source_ids[doc.source_file] = int(cursor.lastrowid)
        for candidate in candidates:
            con.execute(
                """
                INSERT OR IGNORE INTO star_candidate_examples
                    (
                        source_document_id, evidence_text, situation, task, action, result,
                        skills_json, score, confidence, review_notes, created_at
                    )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    source_ids[candidate.source_file],
                    candidate.evidence_text,
                    candidate.situation,
                    candidate.task,
                    candidate.action,
                    candidate.result,
                    "; ".join(candidate.skills),
                    candidate.score,
                    candidate.confidence,
                    candidate.review_notes,
                    created_at,
                ),
            )


def write_markdown_report(path: Path, docs: list[ParsedDocument], candidates: list[StarCandidate]) -> None:
    lines = [
        "# STAR Candidate Review",
        "",
        "Generated from `personal_experience` sources. Use this as a shortlist: the highest-scoring examples are the best candidates for fully polished STAR interview answers and cover-letter evidence.",
        "",
        f"- Sources parsed: `{len(docs)}`",
        f"- STAR candidates loaded: `{len(candidates)}`",
        "",
        "## Best Candidates",
        "",
    ]
    for index, candidate in enumerate(candidates[:20], start=1):
        lines.extend(
            [
                f"### {index}. {candidate.source_file} — score {candidate.score:.2f}",
                "",
                f"- Skills: {', '.join(candidate.skills) if candidate.skills else 'none inferred'}",
                f"- Confidence: `{candidate.confidence:.2f}`",
                f"- Review notes: {candidate.review_notes}",
                f"- Situation: {candidate.situation}",
                f"- Task: {candidate.task}",
                f"- Action: {candidate.action}",
                f"- Result: {candidate.result}",
                "",
                "<details>",
                "<summary>Source evidence</summary>",
                "",
                candidate.evidence_text,
                "",
                "</details>",
                "",
            ]
        )
    path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")


def write_csv(path: Path, candidates: list[StarCandidate]) -> None:
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "source_file",
                "score",
                "confidence",
                "skills",
                "situation",
                "task",
                "action",
                "result",
                "review_notes",
                "evidence_text",
            ],
        )
        writer.writeheader()
        for candidate in candidates:
            writer.writerow(
                {
                    "source_file": candidate.source_file,
                    "score": candidate.score,
                    "confidence": candidate.confidence,
                    "skills": "; ".join(candidate.skills),
                    "situation": candidate.situation,
                    "task": candidate.task,
                    "action": candidate.action,
                    "result": candidate.result,
                    "review_notes": candidate.review_notes,
                    "evidence_text": candidate.evidence_text,
                }
            )


def hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def normalise_text(text: str) -> str:
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def redact_personal_data(text: str) -> str:
    text = re.sub(r"\b[\w.-]+@[\w.-]+\.\w+\b", "[redacted email]", text)
    text = re.sub(r"\b(?:\+?\d[\d\s()]{8,}\d)\b", "[redacted phone]", text)
    text = re.sub(
        r"\bShort answer\s+\d+\s+QUESTION\s+.*?(?=\b(?:As|During|When|In my|Through|At|While|Following)\b)",
        "",
        text,
        flags=re.S,
    )
    text = re.sub(
        r"^\s*when you turned research findings.*?(?=\b(?:As|During|When I|In my|Through|At|While|Following)\b)",
        "",
        text,
        flags=re.I | re.S,
    )
    return normalise_text(text)


if __name__ == "__main__":
    raise SystemExit(main())
