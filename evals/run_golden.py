"""Run the golden set against the pipeline and save the evidence.

    GRADEMATE_OFFLINE=1 python -m evals.run_golden
    python -m evals.run_golden --k 1
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

from evals.judge import JUDGE_MODEL, THRESHOLD, judge
from src.answer import answer
from src.index import load
from src.llm import CHAT_MODEL, OFFLINE, embed_model_name

GOLDEN = Path("evals/golden.yaml")
RESULTS = Path("evals/results")


def score(item: dict, result) -> tuple[bool, list[str]]:
    why = []
    if result.status != item["expect"]:
        why.append(
            f"expected {item['expect']}, got {result.status} ({result.reason or 'no reason'})"
        )
    if item["expect"] == "answered":
        cited = {s["doc_id"] for s in result.sources}
        why += [f"did not cite {d}" for d in item.get("must_cite", []) if d not in cited]
        text = result.text.lower()
        why += [
            f"did not mention '{m}'"
            for m in item.get("must_mention", [])
            if m.lower() not in text
        ]
        if "must_match" in item and not re.search(item["must_match"], result.text):
            why.append("answer did not match its required format")
    return (not why), why


def run(k: int = 5) -> dict:
    spec = yaml.safe_load(GOLDEN.read_text(encoding="utf-8"))
    index = load()
    chunk_text = {chunk.id: chunk.text for chunk in index.chunks}
    rows = []
    for item in spec["items"]:
        result = answer(index, item["question"], k=k)
        ok, why = score(item, result)
        verdict = None
        if ok and result.status == "answered":
            sources = "\n\n".join(chunk_text[source["chunk_id"]] for source in result.sources)
            support, reason = judge(item["question"], sources, result.text, item.get("must_mention"))
            verdict = {"score": support, "reason": reason}
            if support < THRESHOLD:
                ok = False
                why.append(f"judge: {support:.2f} below {THRESHOLD:.2f}: {reason}")
        rows.append({
            "id": item["id"],
            "type": item["type"],
            "pass": ok,
            "why": why,
            "status": result.status,
            "answer": result.text,
            "cited": [s["doc_id"] for s in result.sources],
            "judge": verdict,
        })
        print(f"{'PASS' if ok else 'FAIL'}  {item['id']}  {item['type']:<9}  {item['question']}")
        for w in why:
            print(f"        {w}")
    passed = sum(r["pass"] for r in rows)
    report = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "mode": "offline" if OFFLINE else "live",
        "chat_model": "offline/extractive" if OFFLINE else CHAT_MODEL,
        "embed_model": embed_model_name(),
        "judge_model": JUDGE_MODEL,
        "k": k,
        "passed": passed,
        "total": len(rows),
        "pass_rate": round(passed / len(rows), 2),
        "threshold": spec["threshold"],
        "items": rows,
    }
    RESULTS.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d-%H%M")
    out = RESULTS / f"{stamp}-{report['mode']}-k{k}.json"
    out.write_text(json.dumps(report, indent=1), encoding="utf-8")
    print(f"\n{passed}/{len(rows)} passed · pass rate {report['pass_rate']:.2f} · threshold {spec['threshold']}")
    print(f"wrote {out}")
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--k", type=int, default=0)
    r = run(k=ap.parse_args().k)
    sys.exit(0 if r["pass_rate"] >= r["threshold"] else 1)
