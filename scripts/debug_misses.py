import json

from scripts.check_parse import explained_by_page_break, squash, squash_pages
from src.config import MVP_FIELDS, PARSED_DIR
from src.cuad import load_contracts

CONTEXT = 50
MIN_ANCHOR = 12


def longest_prefix(span: str, text: str) -> int:
    lo, hi = 0, len(span)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if span[:mid] in text:
            lo = mid
        else:
            hi = mid - 1
    return lo


def longest_suffix(span: str, text: str) -> int:
    lo, hi = 0, len(span)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if span[len(span) - mid :] in text:
            lo = mid
        else:
            hi = mid - 1
    return lo


def find_anchor(span: str, text: str) -> tuple[int, int, int] | None:
    """Return (span_offset, length, parsed_pos) using a unique middle/suffix slice."""
    if len(span) < MIN_ANCHOR:
        return None

    max_w = min(40, len(span))
    for w in range(max_w, MIN_ANCHOR - 1, -2):
        # Prioritize suffix and middle offsets before scanning left-to-right
        candidates = [len(span) - w, (len(span) - w) // 2]
        step = max(1, (len(span) - w) // 8)
        candidates.extend(range(0, len(span) - w + 1, step))

        seen = set()
        for off in candidates:
            if off < 0 or off in seen:
                continue
            seen.add(off)
            sub = span[off : off + w]
            if text.count(sub) == 1:
                return off, w, text.find(sub)

    m = longest_suffix(span, text)
    if m >= MIN_ANCHOR:
        off = len(span) - m
        return off, m, text.find(span[off:])
    return None


def local_divergence(span: str, text: str, est_start: int) -> tuple[int, int]:
    """Find the best alignment near est_start and return (local_match_len, aligned_start)."""
    best_start = est_start
    best_n = -1
    best_score = -1
    probe = min(30, len(span))

    for start in range(max(0, est_start - 20), min(len(text), est_start + 21)):
        n = 0
        while n < len(span) and start + n < len(text) and span[n] == text[start + n]:
            n += 1
        score = sum(
            1 for i in range(probe) if start + i < len(text) and span[i] == text[start + i]
        )
        if (n, score) > (best_n, best_score):
            best_n, best_score, best_start = n, score, start

    return best_n, best_start


def main(parsed_name: str = "docling.jsonl", limit: int = 25) -> None:
    parsed = {}
    with open(PARSED_DIR / parsed_name, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            parsed[r["contract_id"]] = squash_pages(r["pages"])

    shown = 0
    for c in load_contracts():
        if c.contract_id not in parsed:
            continue
        text = parsed[c.contract_id]
        for field in MVP_FIELDS:
            for raw in c.annotations[field].spans:
                s = squash(raw)
                if s in text or explained_by_page_break(raw, text) or shown >= limit:
                    continue
                shown += 1
                n = longest_prefix(s, text)
                reliable_prefix = n >= 25 or (n >= MIN_ANCHOR and text.count(s[:n]) == 1)

                if reliable_prefix:
                    pos = text.find(s[:n])
                    print(
                        f"\n[{shown}] {c.contract_id[:45]} | {field} | span {len(s)} chars, "
                        f"matches {n} then diverges"
                    )
                    print("  span next  :", s[n : n + CONTEXT])
                    end = pos + n
                    print("  parsed next:", text[end : end + CONTEXT])
                    continue

                anchor = find_anchor(s, text)
                if anchor is None:
                    print(
                        f"\n[{shown}] {c.contract_id[:45]} | {field} | span {len(s)} chars, "
                        f"no unique >={MIN_ANCHOR}-char anchor"
                    )
                    print("  span full  :", s[:CONTEXT])
                    continue

                off, w, anchor_pos = anchor
                local_n, aligned_start = local_divergence(s, text, max(0, anchor_pos - off))
                print(
                    f"\n[{shown}] {c.contract_id[:45]} | {field} | span {len(s)} chars, "
                    f"anchored at [{off}:{off + w}] -> local match {local_n}"
                )
                print("  span next  :", s[local_n : local_n + CONTEXT])
                end = aligned_start + local_n
                print("  parsed next:", text[end : end + CONTEXT])


if __name__ == "__main__":
    main()