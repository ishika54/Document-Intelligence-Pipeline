import csv
import json

import pypdfium2 as pdfium
from src.cuad import find_pdfs
from src.config import INVENTORY_CSV, PDF_DIR, SPLITS_JSON

SCANNED_CHARS_PER_PAGE = 100


def main() -> None:
    
    splits = json.loads(SPLITS_JSON.read_text())
    split_of = {cid: s for s, ids in splits.items() for cid in ids}
    pdfs = find_pdfs(split_of)

    missing = [cid for cid in split_of if cid not in pdfs]
    print(f"pdfs found: {len(pdfs)}, contracts without a matching pdf: {len(missing)}")
    print("missing examples:", missing[:3])

    rows = []
    for cid, split in split_of.items():
        if cid not in pdfs:
            continue
        doc = pdfium.PdfDocument(pdfs[cid])
        n_pages = len(doc)
        chars = sum(len(doc[i].get_textpage().get_text_range()) for i in range(n_pages))
        per_page = chars / max(n_pages, 1)
        rows.append(dict(contract_id=cid, split=split, pages=n_pages,
                         chars_per_page=round(per_page),
                         likely_scanned=per_page < SCANNED_CHARS_PER_PAGE))

    with open(INVENTORY_CSV, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    scanned = sum(r["likely_scanned"] for r in rows)
    pages = sorted(r["pages"] for r in rows)
    print(f"likely scanned: {scanned}/{len(rows)}")
    print(f"pages median {pages[len(pages)//2]}, max {pages[-1]}, total {sum(pages)}")


if __name__ == "__main__":
    main()
