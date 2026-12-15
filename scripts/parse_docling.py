import json
import logging
import sys
import time

from docling.document_converter import DocumentConverter

from src.config import PARSED_DIR, SPLITS_JSON, SUBSET_SIZE
from src.cuad import find_pdfs

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)


def done_ids(out_path) -> set[str]:
    if not out_path.exists():
        return set()
    with open(out_path, encoding="utf-8") as f:
        return {json.loads(line)["contract_id"] for line in f}


def main(subset: bool) -> None:
    PARSED_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PARSED_DIR / "docling.jsonl"

    splits = json.loads(SPLITS_JSON.read_text())
    ids = splits["dev"][:SUBSET_SIZE] if subset else sum(splits.values(), [])
    pdfs = find_pdfs(ids)

    finished = done_ids(out_path)
    todo = [i for i in ids if i in pdfs and i not in finished]
    log.info("%d to parse (%d already done)", len(todo), len(finished))

    converter = DocumentConverter()
    failed = []
    with open(out_path, "a", encoding="utf-8") as out:
        for cid in todo:
            start = time.time()
            try:
                doc = converter.convert(pdfs[cid]).document
                pages = [
                    {"page": n, "text": doc.export_to_markdown(page_no=n)}
                    for n in sorted(doc.pages)
                ]
            except Exception:
                log.exception("failed: %s", cid)
                failed.append(cid)
                continue
            seconds = round(time.time() - start, 1)
            out.write(json.dumps({"contract_id": cid, "parser": "docling",
                                  "seconds": seconds, "pages": pages}) + "\n")
            out.flush()
            log.info("%s: %d pages, %.1fs", cid[:40], len(pages), seconds)

    log.info("done: %d total in file, %d failed this run", len(done_ids(out_path)), len(failed))
    for cid in failed:
        log.info("failed id: %s", cid)


if __name__ == "__main__":
    main(subset="--all" not in sys.argv)