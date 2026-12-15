from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
CUAD_JSON = RAW_DIR / "CUADv1.json"
SPLITS_JSON = ROOT / "data" / "splits.json"
PDF_DIR = ROOT / "data" / "pdfs"
INVENTORY_CSV = ROOT / "data" / "pdf_inventory.csv"
PARSED_DIR = ROOT / "data" / "parsed"
RESULTS_DIR = ROOT / "data" / "results"
SUBSET_SIZE = 30

SEED = 42
SPLIT_RATIOS = {"train": 0.6, "dev": 0.2, "test": 0.2}

MVP_FIELDS = [
    "Parties",
    "Agreement Date",
    "Effective Date",
    "Expiration Date",
    "Renewal Term",
    "Governing Law",
    "Termination For Convenience",
    "Anti-Assignment",
    "Cap On Liability",
]

PDF_NAME_OVERRIDES = {
    "HarpoonTherapeuticsInc_20200312_10-K_EX-10.18_12051356_EX-10.18_Development Agreement":
    "HarpoonTherapeuticsInc_20200312_10-K_EX-10.18_12051356_EX-10.18_Development Agreement_Option Agreement",
}

LLM_MODEL = "openai/gpt-oss-20b"
REASONING_EFFORT = "low"
MAX_COMPLETION_TOKENS = 3000