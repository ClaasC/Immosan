"""Kommandozeile:
  python -m giveaway.cli extract  --post post.json
  python -m giveaway.cli evaluate --testset data/testset/testset.jsonl [--out results.jsonl]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .evaluate import evaluate, load_testset
from .extract import extract
from .llm import MistralLLM
from .schema import Post


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="giveaway")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("extract", help="einen Post auswerten")
    p1.add_argument("--post", type=Path, required=True)
    p2 = sub.add_parser("evaluate", help="Testdatensatz auswerten und Genauigkeit messen")
    p2.add_argument("--testset", type=Path, required=True)
    p2.add_argument("--out", type=Path, help="Rohergebnisse als JSONL speichern")
    args = ap.parse_args(argv)

    llm = MistralLLM()
    if args.cmd == "extract":
        post = Post.model_validate_json(args.post.read_text(encoding="utf-8"))
        print(extract(post, llm).model_dump_json(indent=2))
        return 0

    results = []
    for post, gold in load_testset(args.testset):
        try:
            results.append((post, extract(post, llm), gold))
        except ValueError as err:
            print(f"FEHLER {err}", file=sys.stderr)
    if args.out:
        with args.out.open("w", encoding="utf-8") as fh:
            for post, ex, _ in results:
                fh.write(json.dumps({"post_id": post.post_id, "extraction": json.loads(ex.model_dump_json())}, ensure_ascii=False) + "\n")
    print(evaluate(results).render())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
