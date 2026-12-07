#!/usr/bin/env python3
"""Evaluate skill descriptions and detect trigger-overlap risks across skills/*/SKILL.md."""

from __future__ import annotations

import argparse
import re
from pathlib import Path

STOPWORDS = {
    "a", "an", "and", "or", "the", "for", "to", "of", "in", "on", "with", "when", "use",
    "this", "that", "is", "are", "by", "from", "as", "into", "before", "after", "only",
    "khi", "va", "hoac", "cho", "cua", "trong", "voi", "dung", "de", "cac", "nay", "sau",
    "truoc", "nhu", "neu", "can", "khong", "ve", "theo", "ma", "tu", "den", "la", "mot",
    "skill", "user", "agent", "code", "file", "project",
}


def parse_frontmatter(text: str) -> tuple[str, str]:
    normalized = text.replace("\r\n", "\n")
    match = re.match(r"\A---\n(.*?)\n---\n", normalized, flags=re.S)
    if not match:
        return "", ""
    block = match.group(1)
    name_match = re.search(r"^name:\s*(.+?)\s*$", block, flags=re.M)
    name = name_match.group(1).strip().strip("\"'") if name_match else ""

    desc_match = re.search(r"^description:\s*(?:>\s*\n((?:\s+.*\n?)+)|(.+?))\s*$", block, flags=re.M)
    if not desc_match:
        return name, ""
    if desc_match.group(1):
        desc = " ".join(line.strip() for line in desc_match.group(1).splitlines())
    else:
        desc = desc_match.group(2).strip().strip("\"'")
    return name, desc


def tokenize(text: str) -> set[str]:
    tokens = re.findall(r"[a-zA-Z0-9_-]{3,}", text.lower())
    return {t for t in tokens if t not in STOPWORDS}


def jaccard(a: set[str], b: set[str]) -> float:
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def analyze_skills(skills_dir: Path, top_n: int = 10) -> dict:
    skills = []
    warnings = []

    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        name, desc = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        folder = skill_md.parent.name
        if not name:
            warnings.append(f"{folder}: missing `name` in frontmatter")
        if not desc:
            warnings.append(f"{folder}: missing `description` in frontmatter")
        else:
            words = desc.split()
            if len(words) > 130:
                warnings.append(f"{folder}: description is long ({len(words)} words > 130)")
            if not re.search(r"\b(khi|when|use|trigger|dùng|load)\b", desc, flags=re.I):
                warnings.append(f"{folder}: description lacks explicit trigger cue (when/khi/use/trigger)")

        skills.append({"folder": folder, "name": name or folder, "desc": desc, "tokens": tokenize(desc)})

    overlaps = []
    for i in range(len(skills)):
        for j in range(i + 1, len(skills)):
            score = jaccard(skills[i]["tokens"], skills[j]["tokens"])
            if score >= 0.15:
                shared = sorted(skills[i]["tokens"] & skills[j]["tokens"])
                overlaps.append(
                    {
                        "a": skills[i]["name"],
                        "b": skills[j]["name"],
                        "score": score,
                        "shared": shared[:8],
                    }
                )

    overlaps.sort(key=lambda item: item["score"], reverse=True)
    return {"count": len(skills), "warnings": warnings, "overlaps": overlaps[:top_n]}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit skill descriptions and trigger overlaps.")
    parser.add_argument("--skills-dir", type=Path, default=Path("skills"), help="Path to skills directory.")
    parser.add_argument("--top", type=int, default=10, help="Top overlapping pairs to show.")
    args = parser.parse_args(argv)

    report = analyze_skills(args.skills_dir, top_n=args.top)
    print(f"# Skill Trigger Matrix Report ({report['count']} skills)\n")

    print("## Description Quality Warnings")
    if not report["warnings"]:
        print("- None")
    else:
        for w in report["warnings"]:
            print(f"- {w}")

    print("\n## Top Trigger-Overlap Pairs (Jaccard >= 0.15)")
    if not report["overlaps"]:
        print("- None")
    else:
        print("| Skill A | Skill B | Similarity | Shared Tokens |")
        print("|---|---|---:|---|")
        for item in report["overlaps"]:
            shared = ", ".join(item["shared"])
            print(f"| `{item['a']}` | `{item['b']}` | {item['score']:.2f} | {shared} |")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
