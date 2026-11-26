"""Faithfulness and answer relevancy (RAGAS, Es et al. 2024) for an
eval:generate run, and optionally two context metrics: context relevance
(are the retrieved contexts relevant to the question?) and context precision
without reference (were they useful for the answer?).

Usage (inside the jobai-ragas image, host network):
    python evaluation/ragas/ragas_eval.py <generate run dir> \
        [--judge-base-url http://localhost:11434/v1] [--judge-model llama3.1:8b]
        [--max-tokens 4096] [--reasoning-effort none] [--temperature 0]
        [--metrics faithfulness,answer_relevancy,context_relevance,context_precision]

The judge is any OpenAI-compatible endpoint (API key from JUDGE_API_KEY);
answer relevancy embeds with the local embedding server, the same model the
pipeline retrieves with (its name is part of the relevancy cache key). Scores are cached per judge so a rerun only
evaluates new answers. Writes <run dir>/ragas-<judge>.csv.

Quota, authentication and connection errors stop the run without being
cached, so a rerun retries those answers; other failures are cached as NaN.
The CSV holds only the metrics of the last call: list every metric wanted
(the cached ones cost nothing).
"""

from __future__ import annotations

import argparse
import asyncio
import csv
import hashlib
import json
import math
import os
import urllib.request
from pathlib import Path

import openai
from openai import AsyncOpenAI
from ragas.embeddings import BaseRagasEmbedding
from ragas.llms import llm_factory
from ragas.metrics.collections import (
    AnswerRelevancy,
    ContextPrecisionWithoutReference,
    ContextRelevance,
    Faithfulness,
)

METRICS = ("faithfulness", "answer_relevancy", "context_relevance", "context_precision")

CACHE_DIR = Path(__file__).resolve().parents[1] / "ragas-cache"


def served_embedding_model(embed_url: str) -> str:
    """The model the local embedding server reports (its /health endpoint)."""
    health = embed_url.rsplit("/", 1)[0] + "/health"
    with urllib.request.urlopen(health, timeout=30) as res:
        return json.load(res)["embeddingModel"]


class E5Embeddings(BaseRagasEmbedding):
    """Local e5-family server; RAGAS compares questions, so the query prefix applies."""

    def __init__(self, url: str):
        super().__init__()
        self.url = url

    def _embed(self, texts: list[str]) -> list[list[float]]:
        body = json.dumps({"texts": texts, "type": "query"}).encode()
        req = urllib.request.Request(self.url, body, {"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=120) as res:
            return json.load(res)["embeddings"]

    def embed_text(self, text: str, **kwargs) -> list[float]:
        return self._embed([text])[0]

    async def aembed_text(self, text: str, **kwargs) -> list[float]:
        return await asyncio.to_thread(self.embed_text, text)

    def embed_texts(self, texts: list[str], **kwargs) -> list[list[float]]:
        return self._embed(texts)

    async def aembed_texts(self, texts: list[str], **kwargs) -> list[list[float]]:
        return await asyncio.to_thread(self._embed, texts)


# Failures that say nothing about the answer: never cache them, stop the run.
TRANSIENT = (
    openai.RateLimitError,
    openai.AuthenticationError,
    openai.PermissionDeniedError,
    openai.APIConnectionError,
    openai.InternalServerError,
)


def transient(exc: BaseException | None) -> bool:
    seen = set()
    while exc is not None and id(exc) not in seen:
        if isinstance(exc, TRANSIENT):
            return True
        seen.add(id(exc))
        exc = exc.__cause__ or exc.__context__
    return False


def cache_key(judge: str, metric: str, row: dict) -> str:
    payload = json.dumps([judge, metric, row["question"], row["answer"], row["contexts"]])
    return hashlib.sha256(payload.encode()).hexdigest()


async def score(metric_name, metric, row, judge, cache, lock, sem, key_judge=None):
    # Answer relevancy also depends on the embedding model, so its key names it.
    key = cache_key(key_judge or judge, metric_name, row)
    if key in cache:
        return cache[key]["value"], cache[key].get("error")
    async with sem:
        try:
            if metric_name in ("faithfulness", "context_precision"):
                result = await metric.ascore(
                    user_input=row["question"], response=row["answer"], retrieved_contexts=row["contexts"]
                )
            elif metric_name == "context_relevance":
                result = await metric.ascore(user_input=row["question"], retrieved_contexts=row["contexts"])
            else:
                result = await metric.ascore(user_input=row["question"], response=row["answer"])
            value, error = float(result.value), None
        except Exception as exc:  # recorded and reported as a NaN rate
            if transient(exc):
                raise
            value, error = math.nan, f"{type(exc).__name__}: {exc}"[:300]
    entry = {"key": key, "judge": judge, "metric": metric_name, "value": value, "error": error}
    async with lock:
        cache[key] = entry
        with open(CACHE_DIR / f"{safe(judge)}.jsonl", "a") as fh:
            fh.write(json.dumps(entry) + "\n")
    return value, error


def safe(name: str) -> str:
    return "".join(c if c.isalnum() or c in ".-" else "_" for c in name)


async def main_async(args: argparse.Namespace) -> None:
    rows = [json.loads(line) for line in (args.run_dir / "answers.jsonl").read_text().splitlines() if line.strip()]
    rows = [r for r in rows if r.get("answer")][: args.limit]
    judge = f"{args.judge_base_url}|{args.judge_model}"
    if args.reasoning_effort:
        judge += f"@reasoning={args.reasoning_effort}"
    if args.temperature is not None:
        judge += f"@temperature={args.temperature:g}"

    CACHE_DIR.mkdir(exist_ok=True)
    cache_path = CACHE_DIR / f"{safe(judge)}.jsonl"
    cache = {}
    if cache_path.exists():
        for line in cache_path.read_text().splitlines():
            if line.strip():
                entry = json.loads(line)
                cache[entry["key"]] = entry

    client = AsyncOpenAI(base_url=args.judge_base_url, api_key=os.environ.get("JUDGE_API_KEY", "ollama"))
    # RAGAS defaults to max_tokens=1024, which truncates the faithfulness
    # verdicts for long answers. The judge's context window must also fit the
    # retrieved contexts (with Ollama, set num_ctx in the model, e.g. 16384).
    extra = {"reasoning_effort": args.reasoning_effort} if args.reasoning_effort else {}
    llm = llm_factory(args.judge_model, provider="openai", client=client, max_tokens=args.max_tokens, **extra)
    if args.temperature is not None:
        # RAGAS forces temperature 1.0 on GPT-5+ models, but with
        # reasoning_effort none they accept 0, as the relevance judge uses.
        mapper = llm._map_provider_params
        llm._map_provider_params = lambda: {**mapper(), "temperature": args.temperature}
    factories = {
        "faithfulness": lambda: Faithfulness(llm=llm),
        "answer_relevancy": lambda: AnswerRelevancy(llm=llm, embeddings=E5Embeddings(args.embed_url)),
        "context_relevance": lambda: ContextRelevance(llm=llm),
        "context_precision": lambda: ContextPrecisionWithoutReference(llm=llm),
    }
    names = [m.strip() for m in args.metrics.split(",") if m.strip()]
    unknown = [m for m in names if m not in factories]
    if unknown:
        raise SystemExit(f"unknown metrics {unknown}; known: {', '.join(METRICS)}")
    metrics = {name: factories[name]() for name in names}
    # Only answer relevancy embeds; the other metrics run without the embedding server.
    key_judges = {}
    if "answer_relevancy" in metrics:
        embed_model = served_embedding_model(args.embed_url)
        key_judges["answer_relevancy"] = f"{judge}|{embed_model}"
        print(f"judge={judge} embeddings={embed_model}")
    else:
        print(f"judge={judge}")
    lock, sem = asyncio.Lock(), asyncio.Semaphore(args.concurrency)

    async def evaluate_row(row):
        out = {"queryId": row["queryId"], "category": row.get("category"), "lang": row.get("lang")}
        for name, metric in metrics.items():
            out[name], out[f"{name}_error"] = await score(
                name, metric, row, judge, cache, lock, sem, key_judges.get(name)
            )
        return out

    results = await asyncio.gather(*(evaluate_row(r) for r in rows))
    out_path = args.run_dir / f"ragas-{safe(judge.split('|', 1)[1])}.csv"
    with open(out_path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    for name in metrics:
        values = [r[name] for r in results]
        valid = [v for v in values if not math.isnan(v)]
        mean = sum(valid) / len(valid) if valid else math.nan
        print(f"{name}: mean={mean:.3f} n={len(valid)} nan_rate={1 - len(valid) / len(values):.1%}")
    print(f"Written to {out_path}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("run_dir", type=Path)
    parser.add_argument("--judge-base-url", default="http://localhost:11434/v1")
    parser.add_argument("--judge-model", default="llama3.1:8b")
    parser.add_argument("--embed-url", default="http://localhost:8000/embed")
    parser.add_argument("--concurrency", type=int, default=2)
    parser.add_argument("--max-tokens", type=int, default=4096)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--reasoning-effort", help="e.g. none, for OpenAI reasoning models")
    parser.add_argument("--temperature", type=float, help="override the temperature RAGAS sends")
    parser.add_argument(
        "--metrics", default="faithfulness,answer_relevancy", help=f"comma-separated, from {', '.join(METRICS)}"
    )
    asyncio.run(main_async(parser.parse_args()))


if __name__ == "__main__":
    main()
