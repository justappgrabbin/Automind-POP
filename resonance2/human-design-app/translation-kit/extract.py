"""Extract every Chinese passage the Human Design LLM app uses at runtime.

A passage is a maximal run of text on one line that contains Chinese, stopping at
characters that are code syntax (quotes, braces, backslashes, backticks, angle
brackets in TSX), so replacing a passage never touches the code around it.

Writes catalog.json: {passage: [file:line, ...]} for the runtime scope only.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])
OUT = Path(sys.argv[2])

SCOPE = [
    ("human_design", "*.py"),
    ("human_design", "**/*.json"),
    ("human_design", "**/*.md"),
    ("human_design", "**/*.svg"),
    ("references", "**/*.md"),
    ("references", "**/*.json"),
    ("web/src", "*.ts"),
    ("web/src", "*.tsx"),
    ("web/src", "*.json"),
    ("web", "index.html"),
]
CJK = re.compile(r"[㐀-鿿豈-﫿]")
# Characters that end a passage: code syntax and line structure.
STOP = set("\"'`{}\\\n<>|")
FULLWIDTH = re.compile(r"[　-〿＀-￯‘-”…·—]")


def passages(line: str, code: bool):
    """Yield (start, end) spans. A passage runs between code-syntax characters, so a whole
    string literal (numbers and spaces included) or a whole markdown line is one passage.
    In code files, text not inside a string/JSX/template literal (i.e. comments) is skipped."""
    i, n = 0, len(line)
    while i < n:
        if not CJK.match(line[i]):
            i += 1
            continue
        start = i
        while start > 0 and line[start - 1] not in STOP:
            start -= 1
        end = i
        while end < n and line[end] not in STOP:
            end += 1
        if code and start == 0:
            i = end + 1   # no opening delimiter on this line: a comment, not shown to users
            continue
        yield start, end
        i = end + 1


def main():
    catalog: dict[str, list[str]] = {}
    files = []
    for base, pattern in SCOPE:
        for p in sorted((ROOT / base).glob(pattern)):
            if p.is_file() and "__pycache__" not in p.parts and "node_modules" not in p.parts:
                files.append(p)
    for p in files:
        rel = p.relative_to(ROOT).as_posix()
        for no, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for s, e in passages(line, p.suffix in ('.py', '.ts', '.tsx')):
                text = line[s:e].strip()
                if CJK.search(text):
                    catalog.setdefault(text, []).append(f"{rel}:{no}")
    OUT.write_text(json.dumps(catalog, ensure_ascii=False, indent=0), encoding="utf-8")
    chars = sum(len(CJK.findall(k)) for k in catalog)
    print(f"files scanned: {len(files)}  unique passages: {len(catalog)}  Chinese chars (unique): {chars}")


if __name__ == "__main__":
    main()
