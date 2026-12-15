import json
import statistics

from src.config import PARSED_DIR, SPLITS_JSON
from src.textclean import clean


def main() -> None:
    splits = json.loads(SPLITS_JSON.read_text())
    split_of = {cid: s for s, ids in splits.items() for cid in ids}

    est = {}
    with open(PARSED_DIR / "docling.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            text = "\n\n".join(clean(p["text"]) for p in r["pages"])
            est[r["contract_id"]] = len(text) / 4

    vals = sorted(est.values())
    q = lambda p: int(vals[int(p * (len(vals) - 1))])
    print(f"contracts {len(vals)}, est. tokens: median {q(0.5)}, p90 {q(0.9)}, p95 {q(0.95)}, max {q(1.0)}")
    for limit in (16_000, 32_000, 128_000, 200_000):
        n = sum(v > limit for v in vals)
        print(f"over {limit:>7,} tokens: {n}")
    dev = [v for cid, v in est.items() if split_of.get(cid) == "dev"]
    print(f"dev split: {len(dev)} contracts, {int(sum(dev))} est. tokens total, median {int(statistics.median(dev))}")


if __name__ == "__main__":
    main()