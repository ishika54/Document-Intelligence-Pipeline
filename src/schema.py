import re

from pydantic import BaseModel, create_model

from src.config import MVP_FIELDS


class FieldResult(BaseModel):
    value: str | None
    evidence: list[str]


def field_key(name: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", name.lower()).strip("_")


ContractExtraction = create_model(
    "ContractExtraction",
    **{field_key(f): (FieldResult, ...) for f in MVP_FIELDS},
)