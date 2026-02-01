import re
from typing import List


def tokenize(text: str) -> List[str]:
    if not text:
        return []
    return re.split(r"\s+", text.strip())


def chunk_tokens(tokens: List[str], chunk_size: int, overlap: int) -> List[List[str]]:
    if not tokens:
        return []
    if chunk_size <= 0:
        return [tokens]
    if overlap < 0:
        overlap = 0
    result: List[List[str]] = []
    start = 0
    length = len(tokens)
    step = max(chunk_size - overlap, 1)
    while start < length:
        end = min(start + chunk_size, length)
        result.append(tokens[start:end])
        if end == length:
            break
        start += step
    return result


def clean_readme(text: str) -> str:
    text = re.sub(r"!\[[^\]]*\]\([^\)]*\)", " ", text)
    text = re.sub(r"<[^>]+>", " ", text)
    lines = text.splitlines()
    low_value_sections = {
        "contributing",
        "contributors",
        "sponsors",
        "donate",
        "donation",
        "thanks",
        "acknowledgements",
        "acknowledgments",
        "credits",
        "changelog",
        "roadmap",
    }
    filtered_lines: List[str] = []
    skip = False
    for line in lines:
        stripped = line.strip()
        if "[![" in stripped or "shields.io" in stripped or "badge" in stripped:
            continue
        if stripped.startswith("#"):
            heading_text = stripped.lstrip("#").strip().lower()
            if heading_text in low_value_sections:
                skip = True
                continue
            skip = False
        if skip:
            continue
        filtered_lines.append(line)
    return "\n".join(filtered_lines)

