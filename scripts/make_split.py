import json
import random
from collections import defaultdict

from src.config import SEED, SPLIT_RATIOS, SPLITS_JSON
from src.cuad import company_of, load_contracts


def main() -> None:
    contracts = load_contracts()
    by_company = defaultdict(list)
    for c in contracts:
        by_company[company_of(c.contract_id)].append(c.contract_id)

    companies = sorted(by_company)
    random.Random(SEED).shuffle(companies)

    total = len(contracts)
    targets = {k: v * total for k, v in SPLIT_RATIOS.items()}
    splits = {k: [] for k in SPLIT_RATIOS}

    for company in companies:
        # assign each company group to the split furthest below its target
        name = max(splits, key=lambda k: targets[k] - len(splits[k]))
        splits[name].extend(by_company[company])

    for name in splits:
        splits[name].sort()

    SPLITS_JSON.write_text(json.dumps(splits, indent=2))
    print({k: len(v) for k, v in splits.items()}, "companies:", len(companies))


if __name__ == "__main__":
    main()
