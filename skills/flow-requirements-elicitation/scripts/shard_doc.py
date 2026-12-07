#!/usr/bin/env python3
"""Lossless Markdown/text sharding tool for large BA and specification documents.

Splits a large document into sequential shards along Markdown heading boundaries
(never breaking inside fenced code blocks) and generates a compact `00-index.md`
checklist so AI agents can read every shard in order without skipping content.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from dataclasses import dataclass
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$")
FENCE_RE = re.compile(r"^\s*(`{3,}|~{3,})")


@dataclass
class Section:
    title: str
    start_line: int  # 1-based
    lines: list[str]

    @property
    def end_line(self) -> int:
        return self.start_line + len(self.lines) - 1

    @property
    def byte_count(self) -> int:
        return sum(len(line.encode("utf-8")) for line in self.lines)


def slugify(text: str, max_len: int = 40) -> str:
    ascii_text = text.lower()
    ascii_text = re.sub(r"[^a-z0-9]+", "-", ascii_text).strip("-")
    if not ascii_text:
        return "section"
    return ascii_text[:max_len].strip("-") or "section"


def split_into_sections(lines: list[str]) -> list[Section]:
    """Split lines by top-level/sub headings outside fenced code blocks."""
    sections: list[Section] = []
    current_title = "Preamble"
    current_start = 1
    current_lines: list[str] = []
    in_fence = False
    fence_char = ""

    for idx, line in enumerate(lines, start=1):
        fence_match = FENCE_RE.match(line)
        if fence_match:
            marker = fence_match.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_char = marker
            elif marker == fence_char:
                in_fence = False
                fence_char = ""

        if not in_fence:
            heading_match = HEADING_RE.match(line)
            if heading_match and current_lines:
                sections.append(Section(current_title, current_start, current_lines))
                current_title = heading_match.group(2)
                current_start = idx
                current_lines = [line]
                continue
            if heading_match and not current_lines:
                current_title = heading_match.group(2)

        current_lines.append(line)

    if current_lines:
        sections.append(Section(current_title, current_start, current_lines))

    return sections


def split_oversized_section(section: Section, max_lines: int, max_bytes: int) -> list[Section]:
    """Sub-split a single section if it exceeds max_lines or max_bytes."""
    if len(section.lines) <= max_lines and section.byte_count <= max_bytes:
        return [section]

    chunks: list[Section] = []
    buf: list[str] = []
    buf_bytes = 0
    buf_start = section.start_line
    part = 1

    for offset, line in enumerate(section.lines):
        line_bytes = len(line.encode("utf-8"))
        would_exceed = buf and (len(buf) + 1 > max_lines or buf_bytes + line_bytes > max_bytes)
        if would_exceed:
            chunks.append(Section(f"{section.title} (part {part})", buf_start, buf))
            part += 1
            buf = [line]
            buf_bytes = line_bytes
            buf_start = section.start_line + offset
        else:
            buf.append(line)
            buf_bytes += line_bytes

    if buf:
        title = section.title if part == 1 else f"{section.title} (part {part})"
        chunks.append(Section(title, buf_start, buf))

    return chunks


def pack_shards(sections: list[Section], max_lines: int, max_bytes: int) -> list[list[Section]]:
    """Group consecutive small sections into shards without exceeding limits."""
    normalized: list[Section] = []
    for sec in sections:
        normalized.extend(split_oversized_section(sec, max_lines, max_bytes))

    shards: list[list[Section]] = []
    current_group: list[Section] = []
    current_lines = 0
    current_bytes = 0

    for sec in normalized:
        sec_lines = len(sec.lines)
        sec_bytes = sec.byte_count
        if current_group and (
            current_lines + sec_lines > max_lines or current_bytes + sec_bytes > max_bytes
        ):
            shards.append(current_group)
            current_group = [sec]
            current_lines = sec_lines
            current_bytes = sec_bytes
        else:
            current_group.append(sec)
            current_lines += sec_lines
            current_bytes += sec_bytes

    if current_group:
        shards.append(current_group)

    return shards


def shard_document(
    input_path: Path,
    out_dir: Path | None = None,
    max_lines: int = 250,
    max_bytes: int = 12000,
    force: bool = False,
) -> dict:
    try:
        with input_path.open("r", encoding="utf-8", newline="") as fh:
            raw_text = fh.read()
    except UnicodeDecodeError as exc:
        raise ValueError(
            f"Unsupported binary or non-UTF8 file '{input_path.name}'. "
            "Export .docx/.pdf to UTF-8 Markdown or plain text first."
        ) from exc
    lines = raw_text.splitlines(keepends=True)
    total_lines = len(lines)
    total_bytes = len(raw_text.encode("utf-8"))

    if not force and total_lines <= max_lines and total_bytes <= max_bytes:
        return {
            "sharded": False,
            "reason": f"Document fits single-pass threshold ({total_lines} lines, {total_bytes} bytes).",
            "total_lines": total_lines,
            "total_bytes": total_bytes,
            "shards": [],
        }

    target_dir = out_dir or (input_path.parent / f"{input_path.stem}-shards")
    target_dir.mkdir(parents=True, exist_ok=True)

    sections = split_into_sections(lines)
    shard_groups = pack_shards(sections, max_lines=max_lines, max_bytes=max_bytes)

    shard_records = []
    reconstructed: list[str] = []

    for idx, group in enumerate(shard_groups, start=1):
        first_title = group[0].title
        shard_name = f"{idx:02d}-{slugify(first_title)}.md"
        shard_path = target_dir / shard_name
        content = "".join(line for sec in group for line in sec.lines)
        with shard_path.open("w", encoding="utf-8", newline="") as fh:
            fh.write(content)
        reconstructed.append(content)

        start_line = group[0].start_line
        end_line = group[-1].end_line
        headings = "; ".join(sec.title for sec in group)
        shard_records.append(
            {
                "index": idx,
                "file": shard_name,
                "path": str(shard_path),
                "start_line": start_line,
                "end_line": end_line,
                "lines": end_line - start_line + 1,
                "bytes": len(content.encode("utf-8")),
                "headings": headings,
            }
        )

    # Lossless invariant check
    joined = "".join(reconstructed)
    if joined != raw_text:
        raise ValueError("Lossless invariant failed: reconstructed shards do not match source!")

    source_sha = hashlib.sha256(raw_text.encode("utf-8")).hexdigest()[:12]
    index_lines = [
        f"# Shard Index: {input_path.name}",
        "",
        f"- **Source:** `{input_path.name}` ({total_lines} lines, {total_bytes} bytes, sha256:{source_sha})",
        f"- **Total shards:** {len(shard_records)}",
        "- **Reading rule:** Read every shard sequentially from `01` to "
        f"`{len(shard_records):02d}`. Tick `[x]` only after extracting all rules/edge cases.",
        "",
        "| Status | Shard | Lines | Bytes | Headings |",
        "|---|---|---:|---:|---|",
    ]
    for rec in shard_records:
        headings_esc = rec["headings"].replace("|", "\\|")
        if len(headings_esc) > 100:
            headings_esc = headings_esc[:97] + "..."
        index_lines.append(
            f"| [ ] | [{rec['file']}]({rec['file']}) | "
            f"{rec['start_line']}-{rec['end_line']} ({rec['lines']}) | "
            f"{rec['bytes']} | {headings_esc} |"
        )

    index_path = target_dir / "00-index.md"
    index_path.write_text("\n".join(index_lines) + "\n", encoding="utf-8")

    return {
        "sharded": True,
        "index_path": str(index_path),
        "out_dir": str(target_dir),
        "total_lines": total_lines,
        "total_bytes": total_bytes,
        "shard_count": len(shard_records),
        "shards": shard_records,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Split a long BA/spec file into lossless shards.")
    parser.add_argument("input_file", type=Path, help="Path to the source Markdown or text file.")
    parser.add_argument("--out-dir", type=Path, default=None, help="Output directory for shards.")
    parser.add_argument("--max-lines", type=int, default=250, help="Max lines per shard (default: 250).")
    parser.add_argument("--max-bytes", type=int, default=12000, help="Max UTF-8 bytes per shard (default: 12000).")
    parser.add_argument("--force", action="store_true", help="Shard even if file is below thresholds.")
    args = parser.parse_args(argv)

    if not args.input_file.is_file():
        print(f"Error: file not found: {args.input_file}", file=sys.stderr)
        return 1

    result = shard_document(
        args.input_file,
        out_dir=args.out_dir,
        max_lines=args.max_lines,
        max_bytes=args.max_bytes,
        force=args.force,
    )
    if not result["sharded"]:
        print(result["reason"])
        return 0

    print(f"Created {result['shard_count']} lossless shards in {result['out_dir']}")
    print(f"Index: {result['index_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
