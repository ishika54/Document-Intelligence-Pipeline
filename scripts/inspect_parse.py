import json
import sys

from src.config import PARSED_DIR


def main(n: int) -> None:
    rows = [json.loads(line) for line in open(PARSED_DIR / "docling.jsonl", encoding="utf-8")]
    pages = sum(len(r["pages"]) for r in rows)
    secs = sum(r["seconds"] for r in rows)
    chars = sum(len(p["text"]) for r in rows for p in r["pages"])
    print(f"{len(rows)} contracts, {pages} pages, {secs:.0f}s ({secs/pages:.2f}s/page), {chars} chars")
    print(f"projected for 9215 pages: {secs/pages*9215/3600:.1f} h")

    r = rows[n]
    print("\n", r["contract_id"], "| pages:", len(r["pages"]))
    print(r["pages"][0]["text"][:1500])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 0)