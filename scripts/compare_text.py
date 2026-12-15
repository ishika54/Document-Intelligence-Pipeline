import html
import json
import re
from collections import Counter

from src.config import PARSED_DIR
from src.cuad import load_contracts


def tokens(text: str) -> Counter:
    return Counter(re.findall(r"[a-z0-9]+", html.unescape(text).lower()))


def main(parsed_name: str = "docling.jsonl") -> None:
    parsed = {}
    with open(PARSED_DIR / parsed_name, encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            parsed[r["contract_id"]] = " ".join(p["text"] for p in r["pages"])

    rows = []
    for c in load_contracts():
        if c.contract_id not in parsed:
            continue
        ref, got = tokens(c.text), tokens(parsed[c.contract_id])
        overlap = sum((ref & got).values())
        rows.append((c.contract_id, overlap / sum(ref.values()), overlap / sum(got.values())))

    rows.sort(key=lambda r: r[1])
    print(f"{'contract':40s} recall  precision")
    for cid, rec, prec in rows[:10]:
        print(f"{cid[:40]:40s} {rec:.3f}   {prec:.3f}")
    print(f"\nmean recall {sum(r[1] for r in rows)/len(rows):.3f}, "
          f"mean precision {sum(r[2] for r in rows)/len(rows):.3f}")


if __name__ == "__main__":
    main()