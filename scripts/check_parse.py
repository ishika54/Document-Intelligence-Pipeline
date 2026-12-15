import html
import json
import re
from collections import defaultdict

from src.config import MVP_FIELDS, PARSED_DIR
from src.cuad import load_contracts

MIN_SEGMENT = 20

_EDGAR_LINE_RE = re.compile(r"(?im)^\s*source\s*:[^\n]*$")
_EDGAR_INLINE_RE = re.compile(
    r"(?i)\bsource\s*:\s*[a-z0-9 .,&'()/-]+?,\s*"
    r"(?:10-[kq]|8-k|s-\d|f-\d|20-f|def\s*14a|ex-[0-9.]+)[^\n]*?\d{1,2}/\d{1,2}/\d{2,4}"
)
_PAGE_NUM_LINE_RE = re.compile(
    r"(?im)^\s*(?:page\s+\d+(?:\s+of\s+\d+)?|[-\u2013\u2014]\s*\d{1,3}\s*[-\u2013\u2014]|\d{1,3})\s*$"
)
_PAGE_NUM_HEAD_RE = re.compile(
    r"(?i)^\s*(?:page\s+\d+(?:\s+of\s+\d+)?|[-\u2013\u2014]\s*\d{1,3}\s*[-\u2013\u2014]|\d{1,3})\s+"
)
_PAGE_NUM_TAIL_RE = re.compile(
    r"(?i)\s+(?:page\s+\d+(?:\s+of\s+\d+)?|[-\u2013\u2014]\s*\d{1,3}\s*[-\u2013\u2014]|\d{1,3})\s*$"
)


def squash(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", html.unescape(text).lower())


def strip_artifacts(text: str, *, page_boundary: bool = False) -> str:
    text = _EDGAR_LINE_RE.sub("", text)
    text = _EDGAR_INLINE_RE.sub(" ", text)
    text = _PAGE_NUM_LINE_RE.sub("", text)
    if page_boundary:
        text = _PAGE_NUM_HEAD_RE.sub("", text)
        text = _PAGE_NUM_TAIL_RE.sub("", text)
    return text


def squash_pages(pages: list[dict]) -> str:
    cleaned = [strip_artifacts(p["text"], page_boundary=True) for p in pages]
    return squash(" ".join(cleaned))


def trim_edges(segment: str) -> str:
    lines = strip_artifacts(segment).strip().split("\n")
    while lines and len(squash(lines[0])) <= 8:
        lines.pop(0)
    while lines and len(squash(lines[-1])) <= 8:
        lines.pop()
    text = "\n".join(lines)
    text = _PAGE_NUM_HEAD_RE.sub("", text)
    return _PAGE_NUM_TAIL_RE.sub("", text)


def explained_by_page_break(span: str, parsed_text: str) -> bool:
    clean_span = strip_artifacts(span)
    if squash(clean_span) in parsed_text:
        return True

    raw_segments = [squash(trim_edges(s)) for s in re.split(r"\n{2,}", clean_span)]
    segments = [s for s in raw_segments if len(s) >= 8]
    return (
        len(segments) > 1
        and max(len(s) for s in segments) >= MIN_SEGMENT
        and all(s in parsed_text for s in segments)
    )


def main(parsed_name: str = "docling.jsonl") -> None:
    raw_parsed, clean_parsed = {}, {}
    with open(PARSED_DIR / parsed_name, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            cid = r["contract_id"]
            raw_parsed[cid] = squash(" ".join(p["text"] for p in r["pages"]))
            clean_parsed[cid] = squash_pages(r["pages"])

    hits = defaultdict(lambda: [0, 0])
    page_break, unexplained = [], []
    for c in load_contracts():
        if c.contract_id not in raw_parsed:
            continue
        for field in MVP_FIELDS:
            for span in c.annotations[field].spans:
                hits[field][1] += 1
                if squash(span) in raw_parsed[c.contract_id]:
                    hits[field][0] += 1
                elif explained_by_page_break(span, clean_parsed[c.contract_id]):
                    page_break.append((c.contract_id, field))
                else:
                    unexplained.append((c.contract_id, field, span))

    print(f"{len(raw_parsed)} contracts checked")
    for field in MVP_FIELDS:
        found, total = hits[field]
        print(f"{field:30s} {found}/{total}  {found / max(total, 1):.2f}")
    print(f"\nmisses explained by a page break inside the span: {len(page_break)}")
    print(f"unexplained misses: {len(unexplained)}")
    for cid, field, span in unexplained[:10]:
        print(f"- {cid[:35]} | {field} | {span[:150]!r}")


if __name__ == "__main__":
    main()