import json
import unicodedata
from dataclasses import dataclass
from pathlib import Path

from src.config import CUAD_JSON, PDF_DIR, PDF_NAME_OVERRIDES


@dataclass
class Annotation:
    contract_id: str
    category: str
    answerable: bool
    spans: list[str]
    starts: list[int]


@dataclass
class Contract:
    contract_id: str
    text: str
    annotations: dict[str, Annotation]


def load_contracts(path=CUAD_JSON) -> list[Contract]:
    with open(path, encoding="utf-8") as f:
        raw = json.load(f)["data"]

    contracts = []
    for item in raw:
        contract_id = item["title"]
        para = item["paragraphs"][0]
        annotations = {}
        for qa in para["qas"]:
            category = qa["id"].split("__")[-1]
            annotations[category] = Annotation(
                contract_id=contract_id,
                category=category,
                answerable=not qa["is_impossible"],
                spans=[a["text"] for a in qa["answers"]],
                starts=[a["answer_start"] for a in qa["answers"]],
            )
        contracts.append(Contract(contract_id, para["context"], annotations))
    return contracts


def company_of(contract_id: str) -> str:
    return contract_id.split("_")[0]

def _key(name: str) -> str:
    return unicodedata.normalize("NFC", name).strip(" -")


def find_pdfs(contract_ids, pdf_dir: Path = PDF_DIR) -> dict[str, Path]:
    by_key = {_key(p.stem): p for p in pdf_dir.rglob("*") if p.suffix.lower() == ".pdf"}
    found = {}
    for cid in contract_ids:
        path = by_key.get(_key(cid)) or by_key.get(_key(PDF_NAME_OVERRIDES.get(cid, "")))
        if path:
            found[cid] = path
    return found