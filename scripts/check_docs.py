"""Validate Markdown fences and local file/heading links without network access."""
from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LINK_RE = re.compile(r"!?(?:\[[^\]]*\])\(([^)]+)\)")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
tick = chr(96)
INLINE_CODE_RE = re.compile(rf"(?<!{tick})({tick}+)(?!{tick}).*?(?<!{tick})\1(?!{tick})")


def visible_lines(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    result = []
    fence_char = None
    fence_length = 0
    for line in lines:
        stripped = line.lstrip()
        if stripped.startswith("```") or stripped.startswith("~~~"):
            marker = stripped[0]
            length = len(stripped) - len(stripped.lstrip(marker))
            if fence_char is None:
                fence_char, fence_length = marker, length
            elif marker == fence_char and length >= fence_length:
                fence_char, fence_length = None, 0
            result.append("")
            continue
        result.append("" if fence_char else line)
    if fence_char is not None:
        raise ValueError(f"{path.relative_to(ROOT)}: unclosed fenced code block")
    return result


def heading_slugs(lines: list[str]) -> set[str]:
    """Generate GitHub-compatible heading anchors from Markdown lines.

    Implements the GitHub heading slug algorithm:
    1. Remove HTML tags.
    2. Lowercase.
    3. Remove characters that are not word characters, hyphens, or whitespace.
    4. Replace each whitespace character with a hyphen (consecutive whitespace
       produces consecutive hyphens, matching GitHub's behaviour).
    5. Trim leading/trailing hyphens.
    6. Append -1, -2, ... for duplicate headings.
    """
    slugs = set()
    counts: dict[str, int] = {}
    for line in lines:
        match = HEADING_RE.match(line)
        if not match:
            continue
        heading = match.group(1).strip().lower()
        heading = re.sub(r"<[^>]+>", "", heading)
        heading = re.sub(r"[^\w\- \t]", "", heading)
        # Replace each whitespace char individually (don't collapse)
        heading = re.sub(r"\s", "-", heading)
        heading = heading.strip("-")
        count = counts.get(heading, 0)
        counts[heading] = count + 1
        slugs.add(heading if count == 0 else f"{heading}-{count}")
    return slugs


def main() -> int:
    markdown_files = [ROOT / "README.md", ROOT / "PLAN.md", *sorted((ROOT / "docs").rglob("*.md"))]
    errors = []
    cache: dict[Path, tuple[list[str], set[str]]] = {}
    for source in markdown_files:
        try:
            lines = visible_lines(source)
        except (OSError, UnicodeError, ValueError) as exc:
            errors.append(str(exc))
            continue
        cache[source.resolve()] = (lines, heading_slugs(lines))

    for source in markdown_files:
        source_key = source.resolve()
        if source_key not in cache:
            continue
        lines, _slugs = cache[source_key]
        for line_number, line in enumerate(lines, 1):
            for match in LINK_RE.finditer(INLINE_CODE_RE.sub('', line)):
                raw_target = match.group(1).strip()
                if not raw_target:
                    errors.append(f"{source.relative_to(ROOT)}:{line_number}: empty local link")
                    continue
                target = raw_target.split()[0].strip("<>")
                parsed = urlsplit(target)
                if parsed.scheme or parsed.netloc:
                    continue
                relative = unquote(parsed.path)
                target_path = (source.parent / relative).resolve() if relative else source_key
                if not target_path.exists():
                    errors.append(f"{source.relative_to(ROOT)}:{line_number}: broken local link: {target}")
                    continue
                if parsed.fragment and target_path.suffix.lower() == ".md":
                    target_record = cache.get(target_path)
                    if target_record is None:
                        try:
                            target_lines = visible_lines(target_path)
                            target_record = (target_lines, heading_slugs(target_lines))
                            cache[target_path] = target_record
                        except (OSError, UnicodeError, ValueError) as exc:
                            errors.append(str(exc))
                            continue
                    if unquote(parsed.fragment) not in target_record[1]:
                        errors.append(f"{source.relative_to(ROOT)}:{line_number}: missing heading anchor: {target}")

    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    print(f"Documentation checks passed for {len(markdown_files)} Markdown files.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
