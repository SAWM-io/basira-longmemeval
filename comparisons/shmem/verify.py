"""Recount the released verdicts and input lengths without any API or model calls."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCES = {
    "opus": ("claude-opus-5-6", "9162743630376c08e8f9c9e73ce96e69d54a15555644583da84b36595acff00c"),
    "fable": ("claude-fable-5-2", "35d2a40b008d7eb80eb8daff79a45b60c21b9226ec14e741b5cf4ffb79d44222"),
}
FLAGS = ("basira_opus", "shmem_opus", "shmem_fable", "shmem_opus_empty")
COUNTS = ("basira_input", "shmem_input_est", "shmem_same_template_est",
          "shmem_context_bytes_public", "shmem_context_bytes_local")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_rows():
    with (HERE / "questions.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == len({r["question_id"] for r in rows}) == 500, "Expected 500 unique questions")
    for r in rows:
        key = r["question_id"]
        require(re.fullmatch(r"[a-z0-9_]+", key), key)
        for col in FLAGS + COUNTS:
            r[col] = int(r[col])
        require(all(r[col] in (0, 1) for col in FLAGS), key)
        require(all(r[col] > 0 for col in COUNTS), key)
        require(r["basira_grading"] in ("sonnet", "exact"), key)
        require(not r["shmem_opus_empty"] or not r["shmem_opus"], key)
        require(r["basira_grading"] != "exact" or r["basira_opus"], key)
        if r["category"] != "temporal-reasoning":
            require(r["shmem_input_est"] == r["shmem_same_template_est"], key)
    return rows


def compare_source(rows, name, path):
    model, expected = SOURCES[name]
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == expected, f"Unexpected source for {model}")
    source = json.loads(data)
    require(source["model_name"] == model, model)
    results = {r["question_id"]: r for r in source["per_question"]}
    require(len(results) == len(source["per_question"]) == len(rows), model)
    for r in rows:
        key = r["question_id"]
        ref = results[key]
        require(ref["question_type"] == r["category"], key)
        require(ref["qa_correct"] == bool(r["shmem_" + name]), key)
        if name == "opus":
            require(ref["context_chars"] == r["shmem_context_bytes_public"], key)
            require((not ref["generated_answer"].strip()) == bool(r["shmem_opus_empty"]), key)


def scores(rows):
    return {"questions": len(rows),
            **{name: sum(r[name] for r in rows) for name in FLAGS[:3]}}


def inputs(rows, comparison="shmem_input_est"):
    b = sum(r["basira_input"] for r in rows)
    s = sum(r[comparison] for r in rows)
    return {
        "questions": len(rows), "basira": b, "shmem_estimate": s,
        "difference": s - b, "reduction_percent": round(100 * (s - b) / s, 4),
        "basira_shorter": sum(r["basira_input"] < r[comparison] for r in rows),
    }


def recount(rows):
    pairs = Counter((r["basira_opus"], r["shmem_opus"]) for r in rows)
    wins, losses = pairs[1, 0], pairs[0, 1]
    n = wins + losses
    tail = sum(math.comb(n, k) for k in range(min(wins, losses) + 1))
    matching = [r for r in rows if r["shmem_context_bytes_public"] == r["shmem_context_bytes_local"]]
    return {
        "benchmark": "LongMemEval-S cleaned",
        "scores": scores(rows),
        "categories": {g: scores([r for r in rows if r["category"] == g])
                       for g in sorted({r["category"] for r in rows})},
        "grading": dict(Counter(r["basira_grading"] for r in rows)),
        "opus_pairs": {"both": pairs[1, 1], "basira_only": wins, "shmem_only": losses,
                       "neither": pairs[0, 0], "mcnemar_exact_two_sided": min(1.0, 2 * tail / 2**n)},
        "excluding_empty_shmem_opus": scores([r for r in rows if not r["shmem_opus_empty"]]),
        "input_tokens_o200k_base": {
            "evaluated_templates": inputs(rows),
            "common_template_estimate": inputs(rows, "shmem_same_template_est"),
            "matching_context_lengths": inputs(matching),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in SOURCES:
        parser.add_argument("--" + name, type=Path, help="Optional pinned shmem results JSON")
    args = parser.parse_args()
    rows = read_rows()
    for name, path in vars(args).items():
        if path:
            compare_source(rows, name, path)
    result = recount(rows)
    require(result == json.loads((HERE / "summary.json").read_text(encoding="utf-8")),
            "Recomputed totals differ from summary.json")
    print(json.dumps(result, indent=2))
