import re
from pathlib import Path

PATTERNS = {
    "private-key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "aws-key-id": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
    "github-token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})\b"),
    "openai-key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{20,}\b"),
    "world-open-cidr": re.compile(r"[\"'](?:0\.0\.0\.0/0|::/0)[\"']"),
    "privileged-container": re.compile(r"(?:privileged\s*[:=]\s*true|--privileged)\b", re.I),
}
SKIP = {".git", ".terraform", ".venv", "node_modules", "__pycache__", "dist", "build"}


def scan(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("Scan path must be a directory")
    findings = []
    skipped = 0
    for path in sorted(root.rglob("*")):
        if any(part in SKIP for part in path.relative_to(root).parts) or path.is_symlink() or not path.is_file():
            continue
        if path.stat().st_size > 1024 * 1024:
            skipped += 1
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except (UnicodeError, OSError):
            skipped += 1
            continue
        if "\x00" in content:
            skipped += 1
            continue
        for number, line in enumerate(content.splitlines(), 1):
            for rule, pattern in PATTERNS.items():
                if pattern.search(line):
                    # Never print the matched text or any secret value.
                    findings.append({"file": str(path.relative_to(root)), "line": number, "rule": rule})
    return {"findings": findings, "skipped_files": skipped, "note": "Heuristic scan only; findings require review."}
