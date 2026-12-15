from src.config import MVP_FIELDS
from src.schema import field_key

SYSTEM_PROMPT = """You extract information from commercial contracts.

For every requested field return:
- evidence: each passage of the contract that supports the field, copied exactly as written (no paraphrasing, no ellipses). Use an empty list if the contract has no such passage.
- value: a short answer in the format given for the field, or null if there is no evidence.

Use only the contract text. Do not guess. If the contract does not contain the information, return null and an empty evidence list."""

FIELD_INSTRUCTIONS = {
    "Parties": ("The two or more parties who signed the contract.", "entity or individual names"),
    "Agreement Date": ("The date of the contract.", "date as mm/dd/yyyy"),
    "Effective Date": ("The date when the contract is effective.", "date as mm/dd/yyyy"),
    "Expiration Date": ("On what date will the contract's initial term expire?", "date as mm/dd/yyyy, or Perpetual"),
    "Renewal Term": (
        "What is the renewal term after the initial term expires? Includes automatic extensions and unilateral extensions with prior notice.",
        "number of years or months, or Perpetual",
    ),
    "Governing Law": (
        "Which state or country's law governs the interpretation of the contract?",
        "name of a US state, or province and country",
    ),
    "Termination For Convenience": (
        "Can a party terminate the contract without cause, solely by giving notice and allowing a waiting period to expire?",
        "Yes or No",
    ),
    "Anti-Assignment": (
        "Is consent or notice required from a party if the contract is assigned to a third party?",
        "Yes or No",
    ),
    "Cap On Liability": (
        "Does the contract cap liability for breach of a party's obligations? Includes a time limit for bringing claims or a maximum amount for recovery.",
        "Yes or No",
    ),
}


def build_user_prompt(contract_text: str) -> str:
    fields = "\n".join(
        f"- {field_key(f)}: {FIELD_INSTRUCTIONS[f][0]} Value format: {FIELD_INSTRUCTIONS[f][1]}."
        for f in MVP_FIELDS
    )
    return f"Fields to extract:\n{fields}\n\nContract:\n\n{contract_text}"