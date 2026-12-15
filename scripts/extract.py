import argparse
import json
import logging
import os
import time

import openai
import pydantic

from src.config import (LLM_MODEL, MAX_COMPLETION_TOKENS, PARSED_DIR,
                        REASONING_EFFORT, RESULTS_DIR, SPLITS_JSON)
from src.prompt import SYSTEM_PROMPT, build_user_prompt
from src.schema import ContractExtraction
from src.textclean import clean

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
log = logging.getLogger(__name__)


def load_texts(ids: list[str]) -> dict[str, str]:
    wanted = set(ids)
    texts = {}
    with open(PARSED_DIR / "docling.jsonl", encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            if r["contract_id"] in wanted:
                texts[r["contract_id"]] = "\n\n".join(clean(p["text"]) for p in r["pages"])
    return texts


def done_ids(path) -> set[str]:
    if not path.exists():
        return set()
    with open(path, encoding="utf-8") as f:
        records = (json.loads(line) for line in f)
        return {r["contract_id"] for r in records if r["output"] is not None}


def extract_one(client, model: str, text: str):
    kwargs = {}
    if REASONING_EFFORT:
        kwargs["reasoning_effort"] = REASONING_EFFORT
    return client.chat.completions.parse(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": build_user_prompt(text)},
        ],
        response_format=ContractExtraction,
        max_completion_tokens=MAX_COMPLETION_TOKENS,
        **kwargs,
    )


def run(client, split: str, limit: int | None, run_name: str, model: str,
        max_input_tokens: int | None = None, sleep: float = 0) -> None:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = RESULTS_DIR / f"{run_name}.jsonl"

    ids = json.loads(SPLITS_JSON.read_text())[split]
    texts = load_texts(ids)
    candidates = [i for i in ids if i in texts]
    if max_input_tokens:
        candidates = [i for i in candidates if len(texts[i]) / 4 <= max_input_tokens]
        log.info("%d of %d contracts are under %d est. tokens", len(candidates), len(ids), max_input_tokens)
    if limit:
        candidates = candidates[:limit]

    finished = done_ids(out_path)
    todo = [i for i in candidates if i not in finished]
    log.info("%d to extract (%d already done)", len(todo), len(finished))

    with open(out_path, "a", encoding="utf-8") as out:
        for n, cid in enumerate(todo):
            if n and sleep:
                time.sleep(sleep)
            start = time.time()
            record = {"contract_id": cid, "model": model, "output": None, "error": None, "usage": None}
            try:
                completion = extract_one(client, model, texts[cid])
                record["usage"] = completion.usage.model_dump() if completion.usage else None
                parsed = completion.choices[0].message.parsed
                if parsed is None:
                    record["error"] = f"no parsed output, finish_reason={completion.choices[0].finish_reason}"
                else:
                    record["output"] = parsed.model_dump()
            except (openai.OpenAIError, pydantic.ValidationError) as e:
                record["error"] = f"{type(e).__name__}: {e}"
                log.warning("error for %s: %s", cid[:40], record["error"][:200])
            record["seconds"] = round(time.time() - start, 1)
            out.write(json.dumps(record) + "\n")
            out.flush()
            log.info("%s: %s, %.1fs", cid[:40], "ok" if record["output"] else "FAILED", record["seconds"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="dev")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--model", default=LLM_MODEL)
    ap.add_argument("--run", default=None)
    ap.add_argument("--max-input-tokens", type=int)
    ap.add_argument("--sleep", type=float, default=0)
    args = ap.parse_args()

    client = openai.OpenAI(
        base_url=os.environ.get("LLM_BASE_URL"),
        api_key=os.environ.get("LLM_API_KEY", "none"),
        timeout=1800,
    )
    run_name = args.run or "baseline_" + args.model.replace("/", "_")
    run(client, args.split, args.limit, run_name, args.model, args.max_input_tokens, args.sleep)


if __name__ == "__main__":
    main()