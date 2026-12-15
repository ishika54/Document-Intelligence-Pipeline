# %% imports
import pandas as pd

from src.config import MVP_FIELDS
from src.cuad import load_contracts

contracts = load_contracts()

# %% contract length
lengths = pd.Series({c.contract_id: len(c.text) for c in contracts})
print(lengths.describe())
print("approx tokens (chars/4), 95th pct:", int(lengths.quantile(0.95) / 4))

# %% per-category stats
rows = []
for c in contracts:
    for cat, a in c.annotations.items():
        rows.append(
            dict(contract=c.contract_id, category=cat, answerable=a.answerable,
                 n_spans=len(a.spans), span_chars=sum(len(s) for s in a.spans))
        )
df = pd.DataFrame(rows)

stats = (
    df.groupby("category")
    .agg(answerable_rate=("answerable", "mean"),
         avg_spans=("n_spans", lambda s: s[s > 0].mean()),
         avg_span_chars=("span_chars", lambda s: s[s > 0].mean()))
    .sort_values("answerable_rate", ascending=False)
    .round(2)
)
stats["mvp"] = stats.index.isin(MVP_FIELDS)
print(stats.to_string())

# %% examples: answerable vs not, for each MVP field
by_id = {c.contract_id: c for c in contracts}
for field in MVP_FIELDS:
    pos = next(c for c in contracts if c.annotations[field].answerable)
    neg = next((c for c in contracts if not c.annotations[field].answerable), None)
    a = pos.annotations[field]
    print(f"\n[{field}] answerable in {pos.contract_id[:40]}")
    for s, st in zip(a.spans[:2], a.starts[:2]):
        print("  span:", s[:200].replace("\n", " "))
        assert pos.text[st:st + len(s)] == s, "offset mismatch"
    if neg:
        print("  unanswerable in", neg.contract_id[:40])

# %% span offset integrity across the whole dataset
bad = 0
for c in contracts:
    for a in c.annotations.values():
        for s, st in zip(a.spans, a.starts):
            if c.text[st:st + len(s)] != s:
                bad += 1
print("spans whose offset does not match the text:", bad)

# %% save stats for later reference
stats.to_csv("data/category_stats.csv")
