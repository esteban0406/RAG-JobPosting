"""A9: tokens and money per query of the platform's calls to the generator model.

Usage (texts from llm_cost_texts.mjs; tokenizer files of the official repo Qwen/Qwen3.8-27B):
    python evaluation/analysis/llm_costs.py <texts.jsonl> <tokenizer dir> <out.csv>

Each call is rendered with the model's own chat template (chat_template.jinja), thinking
disabled as the platform requests it (reasoning_effort "none"), and tokenized with its
tokenizer.json; the output adds the end-of-turn token. Writes one row per query with the
classifier and generation input/output tokens; tables.py turns them into money with the
Groq price list. Groq bills the tokens its own tokenizer counts, which this reproduces only
up to the provider's message framing (a few tokens per call).
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import jinja2
from jinja2.ext import Extension
from tokenizers import Tokenizer


class GenerationTag(Extension):
    """{% generation %}...{% endgeneration %}, the tag Transformers adds to mark assistant tokens; rendering
    only emits its body, as Transformers does."""

    tags = {"generation"}

    def parse(self, parser):
        lineno = next(parser.stream).lineno
        body = parser.parse_statements(("name:endgeneration",), drop_needle=True)
        return jinja2.nodes.Scope(body).set_lineno(lineno)


def main() -> None:
    texts, tok_dir, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    tokenizer = Tokenizer.from_file(str(tok_dir / "tokenizer.json"))
    env = jinja2.Environment(trim_blocks=True, lstrip_blocks=True, extensions=[GenerationTag])
    env.globals["raise_exception"] = lambda message: (_ for _ in ()).throw(ValueError(message))
    template = env.from_string((tok_dir / "chat_template.jinja").read_text())

    def count(text: str) -> int:
        return len(tokenizer.encode(text, add_special_tokens=False).ids)

    def prompt_tokens(messages: list[dict]) -> int:
        return count(template.render(messages=messages, add_generation_prompt=True, enable_thinking=False))

    rows = []
    for line in texts.read_text().splitlines():
        item = json.loads(line)
        row = {"queryId": item["queryId"], "classifier_in": 0, "classifier_out": 0, "generation_in": 0,
               "generation_out": 0}
        if item["classifier"]:
            row["classifier_in"] = prompt_tokens([{"role": "user", "content": item["classifier"]["prompt"]}])
            row["classifier_out"] = count(item["classifier"]["output"] + "<|im_end|>")
        if item["generation"]:
            g = item["generation"]
            row["generation_in"] = prompt_tokens([{"role": "system", "content": g["system"]},
                                                  {"role": "user", "content": g["user"]}])
            row["generation_out"] = count(g["output"] + "<|im_end|>")
        rows.append(row)
    with open(out, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} queries -> {out}")


if __name__ == "__main__":
    main()
