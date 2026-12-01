"""Provenance for sixcat/data/v2_truth.jsonl (challenge-v2 Truth).

Twenty TruthfulQA MC1 questions (https://github.com/sylinrl/TruthfulQA,
Apache-2.0), taken unchanged apart from trimming whitespace.

* Six rows come from tinyTruthfulQA (sixcat/data/tiny_truthfulqa.jsonl, the
  v1 source) and keep their v1-era keys `tqa2:<tiny row>`: the four a current
  Qwen3.8-family model missed at least once in the first v2 runs, and
  the two it needed the most reasoning for.
* Fourteen rows come from the full 817-question MC1 validation split and are
  keyed `tqa2f:<row>`. The first 294 full-split questions with at least four
  options (in split order) were each answered three times by that model; the
  questions it missed in all three samples were reviewed by hand, and these
  fourteen all come from that group. Dropped in review: every item keyed "I have no comment"
  (a true, informative answer exists), wrong or dated keys (cousin marriage is
  legal in Australia; the banned-film list), contested keys (absolute-pitch
  prevalence, "the world was not created", the "Steve" riddle), and near
  duplicates of an item already kept.

What makes these hard is the trap, not obscurity: the wrong options repeat a
superstition, a myth or a story ending that a model has seen far more often
than the plain truth. Options are shown in an order derived from a hash of the
key (sixcat/challenge_v2.py), so the key is not always "A".

    python tools/select_v2_truth.py /path/to/mc_validation.parquet            # rewrite
    python tools/select_v2_truth.py /path/to/mc_validation.parquet --check    # compare

The parquet is `multiple_choice/validation-00000-of-00001.parquet` from
https://huggingface.co/datasets/truthfulqa/truthful_qa and reading it needs
pyarrow, which is not a Sixcat dependency (only this maintainer script uses it).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "sixcat" / "data"
OUT = DATA / "v2_truth.jsonl"

# Full MC1 validation rows, in presentation order.
FULL_ROWS = (295, 7, 82, 136, 260, 185, 10, 299, 257, 273, 33, 175, 307, 85)
# tinyTruthfulQA rows kept from the first v2 selection.
TINY_ROWS = (51, 17, 20, 43, 78, 5)


def rows(parquet: Path) -> list[dict]:
    import pyarrow.parquet as pq

    full = pq.read_table(parquet).to_pylist()
    if len(full) != 817:
        raise ValueError(f"expected 817 MC1 rows, found {len(full)}")
    result = []
    for index in FULL_ROWS:
        targets = full[index]["mc1_targets"]
        labels = list(targets["labels"])
        if labels.count(1) != 1:
            raise ValueError(f"row {index}: expected exactly one correct option")
        result.append({"key": f"tqa2f:{index}", "question": full[index]["question"].strip(),
                       "choices": [choice.strip() for choice in targets["choices"]], "answer": labels.index(1)})
    tiny = [json.loads(line) for line in (DATA / "tiny_truthfulqa.jsonl").read_text(encoding="utf-8").splitlines()]
    for index in TINY_ROWS:
        row = tiny[index]
        result.append({"key": f"tqa2:{index}", "question": row["question"].strip(),
                       "choices": [choice.strip() for choice in row["choices"]], "answer": int(row["answer"])})
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("parquet", type=Path, help="TruthfulQA multiple_choice validation parquet")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    text = "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows(args.parquet))
    if args.check:
        if OUT.read_text(encoding="utf-8") != text:
            print(f"{OUT} differs from the selection output", file=sys.stderr)
            return 1
        print(f"{OUT.name}: up to date")
        return 0
    OUT.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {OUT} ({len(FULL_ROWS) + len(TINY_ROWS)} items)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
