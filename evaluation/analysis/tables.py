"""LaTeX tables of the Results chapter, generated from the runs' CSV/JSON files.

Usage (from the repository root, image jobai-analysis):
    python evaluation/analysis/tables.py [--out DIR] [--check CHAPTER.tex]

Writes one .tex per table (the whole table environment: caption, label and
tabular) to --out (default Tesis/Desarollo/borradores/tablas/); the chapter
includes them with \\input. It also writes cifras.tex: one \\newcommand per figure
that the prose repeats (abstract, Introduction, Discussion, Conclusions), read by
the preamble. The rest of the prose's figures are checked with
Tesis/Desarollo/check-numbers.py.

--check compares every generated table with the table of the same \\label in a
chapter that still has the tables written by hand: the sequences of numbers must
be identical (regression test, E5 of decisiones-revision-borrador1.md). It exits
with status 1 and prints the differences otherwise.

Numbers are rounded half-up on their decimal representation, as when the tables
were written by hand (0.9175 -> 0.918), and printed with a decimal comma.
The table of failures (tab:res-fallas) is qualitative and stays in the chapter.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np
import pandas as pd

RUNS = Path("evaluation/runs")
# PE1: retrieval run e2 on the test set with 32 systems: the 9 of the final run of
# 2026-10-14 and the 4 added after the first draft's review (E1), reproduced list by
# list, plus the final round's (26-nov): the two missing cells of the 2x2x2 factorial,
# the real Iteration 1 retrieval and the BM25 k1/b grid. Analysed with the final judge
# and with the alternative judge over the e2 pool.
RETRIEVE = RUNS / "2026-11-26T20-23-07-03f71cd-dirty-retrieve-test-e2"
FINAL_JUDGE = "api.openai.com_gpt-6-sol_reasoning_none"
ALT_JUDGE = "anthropic_claude-sonnet-5-5_temperature_default_thinking_between_tools_max_tokens_1024"
ANALYSIS = RETRIEVE / f"analysis-qrels.{FINAL_JUDGE}"
ALT_ANALYSIS = RETRIEVE / f"analysis-qrels.{ALT_JUDGE}"
HUMAN_CHECK = RETRIEVE / "human-check"
# Load test of the context construction (A8) and the generation rungs (A6).
LOAD = RUNS / "2026-11-26T20-36-48-03f71cd-dirty-load-qdrant-test-full"
RUNGS = [("D", "Denso"), ("D+F", "+ filtros"), ("D+F+H", "+ híbrida"), ("full", "+ reordenamiento (completa)")]
RUNG_SUFFIX = {"D": "rung-d", "D+F": "rung-df", "D+F+H": "rung-dfh", "full": "rung-full"}
# Judge validation (kappa files) lives in the final run of 2026-10-14.
KAPPA_RUN = RUNS / "2026-10-14T19-15-49-565eff3-retrieve-test-full"
# Calibration table: (kappa file suffix, name in the thesis), in the thesis order.
CALIBRATION_JUDGES = [
    ("anthropic_claude-sonnet-5-5_temperature_default_thinking_between_tools_max_tokens_1024", "Claude Sonnet 5.5"),
    (FINAL_JUDGE, "GPT-6 Sol, sin razonamiento"),
    ("localhost_11434_llama3.1_8b", "Llama 3.1 8B (juez local)"),
    ("api.openai.com_gpt-4o", "GPT-4o"),
]
# Aggregation route before and after fixing A7.
AGGREGATION = [RUNS / "2026-10-14T22-51-22-de8c6d4-dirty-aggregation-test-full",
               RUNS / "2026-10-15T01-27-38-b7770cd-aggregation-test-full-fix"]
# PE2: answers of the final configuration, scored by RAGAS.
GENERATE = RUNS / "2026-10-14T20-15-22-de8c6d4-dirty-generate-test-full"
RAGAS_FINAL = GENERATE / "ragas-gpt-6-sol_reasoning_none_temperature_0.csv"
RAGAS_LOCAL = GENERATE / "ragas-llama3.1_8b-ctx16k.csv"
# E2: the Iteration 1 answers, scored by RAGAS with the final judge after the review.
GENERATE_ITER1 = RUNS / "2026-10-14T00-59-39-717ba41-dirty-generate-full"
# PE3: local stages (iteration, engine) and provider-side stages per iteration.
LATENCY_LOCAL = {
    ("1", "qdrant"): RUNS / "2026-10-14T00-22-50-717ba41-dirty-latency-qdrant-local",
    ("1", "pgvector"): RUNS / "2026-10-14T00-18-46-717ba41-dirty-latency-pgvector-local",
    ("2", "qdrant"): RUNS / "2026-10-15T00-03-20-de8c6d4-dirty-latency-qdrant-test-full-local",
    ("2", "pgvector"): RUNS / "2026-10-15T00-44-51-de8c6d4-dirty-latency-pgvector-test-full-local",
}
LATENCY_GENERATION = {
    "1": RUNS / "2026-10-14T01-06-11-717ba41-dirty-latency-qdrant-generation",
    "2": RUNS / "2026-11-01T17-44-24-a951cf6-latency-qdrant-test-full-generation",
}
# PE4: vector search on the real corpus, and the store benchmark.
ANN_QUICK = RUNS / "2026-10-14T15-15-43-a5d0782-ann-quick"
BENCH = Path("evaluation/bench/results/summary.csv")
BENCH_EXACT_FILTERED = Path("evaluation/bench/results-scan-limit/exact-filtered.jsonl")

PE1_SYSTEMS = [
    ("ilike", "ILIKE"),
    ("bm25", "BM25"),
    ("qdrant-e5base", "Denso, e5-base-v2 (Iteración~1)"),
    ("pg-exact", "Denso, pgvector exacto"),
    ("pg-hnsw", "Denso, pgvector HNSW"),
    ("qdrant-hnsw", "Denso, Qdrant HNSW"),
    ("qdrant-filtered", "+ filtros"),
    ("qdrant-hybrid", "+ híbrida"),
    ("qdrant-hybrid-rerank", "+ reordenamiento (completa)"),
]
# Systems added after the first draft's review (E1), shown under a separator.
POST_HOC_SYSTEMS = [
    ("bm25-filtered", "BM25 + filtros"),
    ("bm25-filtered-rerank", "BM25 + filtros + reordenamiento"),
    ("qdrant-filtered-rerank", "Completa sin búsqueda híbrida"),
    ("qdrant-hybrid-rerank-nofilter", "Completa sin filtros"),
]
POST_HOC_LABEL = "\\textit{Sistemas complementarios}"
CATEGORIES = [
    ("exact", "Exactas"),
    ("semantic_vocab_mismatch", "Desajuste de vocabulario"),
    ("constraint", "Con restricciones"),
    ("noisy", "Ruidosas"),
]


# ---------------------------------------------------------------- formatting

def num(value: float, decimals: int) -> str:
    """Half-up rounding on the decimal representation, decimal comma."""
    quantum = Decimal(1).scaleb(-decimals)
    text = str(Decimal(repr(float(value))).quantize(quantum, rounding=ROUND_HALF_UP))
    if text.startswith("-") and Decimal(text) == 0:
        text = text[1:]
    return text.replace(".", "{,}")


def signed(value: float, decimals: int = 3) -> str:
    text = num(value, decimals)
    if Decimal(text.replace("{,}", ".")) == 0:
        return f"${text}$"
    return f"${text if text.startswith('-') else '+' + text}$"


def diff_ci(row: pd.Series) -> str:
    return f"{signed(row['mean_diff'])} [{signed(row['ci95_low'])}; {signed(row['ci95_high'])}]"


def thousands(value: int) -> str:
    return f"{value:,}".replace(",", ".")


def table(label: str, caption: str, spec: str, rows: list[str], small: bool = False, font: str | None = None) -> str:
    """A table environment with a rule after every row, as in the rest of the thesis."""
    lines = [
        "\\begin{table}[htbp!]",
        "    \\centering",
        f"    \\caption{{{caption}}}",
        f"    \\label{{{label}}}",
    ]
    if font:
        lines.append(f"    \\{font}")
    elif small:
        lines.append("    \\small")
    lines += [f"    \\begin{{tabular}}{{{spec}}}", "        \\hline"]
    for row in rows:
        lines += [f"        {row}", "        \\hline"]
    lines += ["    \\end{tabular}", "\\end{table}", ""]
    return "\n".join(lines)


def cells(*values: str) -> str:
    return " & ".join(values) + " \\\\"


def separator(columns: int) -> str:
    return f"\\multicolumn{{{columns}}}{{|l|}}{{{POST_HOC_LABEL}}} \\\\"


def header(*names: str) -> str:
    return cells(*[f"\\textbf{{{n}}}" for n in names])


# ---------------------------------------------------------------- data

def summary() -> pd.DataFrame:
    return pd.read_csv(ANALYSIS / "summary.csv").set_index(["group", "system"])


def kappa(judge: str) -> dict:
    return json.loads((KAPPA_RUN / f"kappa-{judge}.json").read_text())


def latency_records(run: Path) -> pd.DataFrame:
    rows = [json.loads(line) for line in (run / "latency.jsonl").read_text().splitlines() if line.strip()]
    return pd.DataFrame(rows)


def p50_p95(values: pd.Series | np.ndarray) -> tuple[float, float]:
    """Linear interpolation between ranks, as percentile() in backend/src/cli/run-context.ts."""
    values = np.asarray(values, dtype=float)
    return float(np.percentile(values, 50)), float(np.percentile(values, 95))


# ---------------------------------------------------------------- tables

def kappa_calibration() -> str:
    rows = [header("Juez", "Acuerdo exacto", "$\\kappa$ binario", "$\\kappa$ ponderado")]
    for judge, name in CALIBRATION_JUDGES:
        cal = kappa(judge)["calibration"]
        low, high = cal["kappa_binary_ci95"]
        rows.append(cells(
            name,
            num(cal["exact_agreement"], 2),
            f"{num(cal['kappa_binary'], 3)} [{num(low, 3)}; {num(high, 3)}]",
            num(cal["kappa_quadratic"], 3),
        ))
    n = kappa(FINAL_JUDGE)["calibration"]["n"]
    return table("tab:res-kappa-cal",
                 f"Acuerdo de los jueces con las etiquetas humanas revisadas en los {n} pares de calibración, "
                 "con IC bootstrap del 95\\,\\%", "|l|c|c|c|", rows, small=True)


def kappa_validation() -> str:
    val = kappa(FINAL_JUDGE)["validation"]
    matrix = np.array(val["confusion_rows_human_cols_judge"])
    rows = [header("Humano $\\backslash$ juez", "0", "1", "2", "3", "Total")]
    for grade, line in enumerate(matrix):
        rows.append(cells(str(grade), *[str(v) for v in line], str(line.sum())))
    rows.append(cells("Total", *[str(v) for v in matrix.sum(axis=0)], str(matrix.sum())))
    return table("tab:res-kappa-val",
                 f"Matriz de confusión de GPT-6 Sol frente a las etiquetas humanas en los {val['n']} pares de validación",
                 "|l|c|c|c|c|c|", rows)


def needs_count() -> int:
    per_query = pd.read_csv(ANALYSIS / "per_query.csv")
    return per_query["info_need"].nunique()


def pe1_global() -> str:
    data = summary()
    measures = ["P@5", "P@10", "nDCG@10", "MRR", "R@10"]
    rows = [header("Sistema", *measures)]
    for system, name in PE1_SYSTEMS:
        rows.append(cells(name, *[num(data.at[("all", system), m], 3) for m in measures]))
    rows.append(separator(len(measures) + 1))
    for system, name in POST_HOC_SYSTEMS:
        rows.append(cells(name, *[num(data.at[("all", system), m], 3) for m in measures]))
    return table("tab:res-pe1-global", f"Calidad de recuperación por sistema (media sobre {needs_count()} necesidades)",
                 "|l|c|c|c|c|c|", rows)


def ladder() -> str:
    data = summary()
    steps = pd.read_csv(ANALYSIS / "ladder.csv")
    steps = steps[(steps["measure"] == "nDCG@10") & (steps["subset"] == "all")].set_index(["system", "reference"])
    rows = [header("Sistema", "nDCG@10", "Diferencia", "$p_{Holm}$"),
            cells("Denso, Qdrant HNSW", num(data.at[("all", "qdrant-hnsw"), "nDCG@10"], 3), "--", "--")]
    for system, reference, name in [("qdrant-filtered", "qdrant-hnsw", "+ filtros"),
                                    ("qdrant-hybrid", "qdrant-filtered", "+ híbrida"),
                                    ("qdrant-hybrid-rerank", "qdrant-hybrid", "+ reordenamiento")]:
        row = steps.loc[(system, reference)]
        rows.append(cells(name, num(data.at[("all", system), "nDCG@10"], 3), diff_ci(row), num(row["p_holm"], 3)))
    row = steps.loc[("qdrant-hybrid-rerank", "qdrant-hnsw")]
    rows.append(cells("Iteración completa frente al denso", "--", diff_ci(row), num(row["p_holm"], 3)))
    return table("tab:res-escalera",
                 "Escalera de componentes: nDCG@10 y diferencia con el peldaño anterior, con IC bootstrap del 95\\,\\% "
                 f"({needs_count()} necesidades)", "|l|c|c|c|", rows)


LADDER_SYSTEMS = ["bm25", "qdrant-e5base", "qdrant-hnsw", "qdrant-filtered", "qdrant-hybrid", "qdrant-hybrid-rerank"]


def system_rows(systems: list[str], value, columns: int, names: dict[str, str] | None = None) -> list[str]:
    """Rows of the final run's systems, then the post hoc ones under a separator."""
    names = {**dict(PE1_SYSTEMS), **dict(POST_HOC_SYSTEMS), **(names or {})}
    rows = [cells(names[s], *value(s)) for s in systems]
    rows.append(separator(columns))
    rows += [cells(names[s], *value(s)) for s, _ in POST_HOC_SYSTEMS]
    return rows


def by_category() -> str:
    data = summary()
    per_query = pd.read_csv(ANALYSIS / "per_query.csv")
    per_category = per_query.groupby("category")["info_need"].nunique()
    short = {"semantic_vocab_mismatch": "Vocabulario", "constraint": "Restricciones"}
    rows = [header("Sistema", *[short.get(c, name) for c, name in CATEGORIES])]
    rows += system_rows(LADDER_SYSTEMS,
                        lambda s: [num(data.at[(f"category={c}", s), "nDCG@10"], 3) for c, _ in CATEGORIES],
                        len(CATEGORIES) + 1)
    sizes = {int(per_category[c]) for c, _ in CATEGORIES}
    size = f"{sizes.pop()} necesidades por categoría" if len(sizes) == 1 else "necesidades por categoría variables"
    return table("tab:res-pe1-categoria", f"nDCG@10 por categoría de consulta ({size})",
                 "|>{\\raggedright\\arraybackslash}p{4.6cm}|c|c|c|c|", rows,
                 small=True)


def compliance() -> str:
    data = summary()
    per_query = pd.read_csv(ANALYSIS / "per_query.csv")
    needs = per_query.loc[per_query["measure"] == "C@5", "info_need"].nunique()
    rows = [header("Sistema", "C@5", "C@10")]
    rows += system_rows(LADDER_SYSTEMS, lambda s: [num(data.at[("all", s), m], 3) for m in ("C@5", "C@10")], 3)
    return table("tab:res-restricciones",
                 f"Cumplimiento de restricciones en las 5 y 10 primeras posiciones ({needs} necesidades)",
                 "|l|c|c|", rows)


def by_language() -> str:
    data = summary()
    per_query = pd.read_csv(ANALYSIS / "per_query.csv")
    n_es = per_query.loc[(per_query["lang"] == "es"), "query_id"].nunique()
    names = {"qdrant-e5base": "Denso, e5-base-v2", "qdrant-hnsw": "Denso, multilingual-e5-base"}
    rows = [header("Sistema", "Español", "Inglés (mismas necesidades)")]
    rows += system_rows(LADDER_SYSTEMS,
                        lambda s: [num(data.at[("lang=es", s), "nDCG@10"], 3),
                                   num(data.at[("lang=en-parallel", s), "nDCG@10"], 3)], 3, names)
    return table("tab:res-pe1-idioma",
                 f"nDCG@10 de las consultas en español y de sus contrapartes en inglés ({n_es} consultas cada una)",
                 "|l|c|c|", rows)


def post_hoc() -> str:
    """Comparisons added after the first draft's review: their own Holm family (posthoc.csv)."""
    names = {**dict(PE1_SYSTEMS), **dict(POST_HOC_SYSTEMS), "qdrant-hybrid-rerank": "Completa"}
    names["qdrant-filtered"] = "Denso + filtros"
    tests = pd.read_csv(ANALYSIS / "posthoc.csv")
    ndcg = tests[tests["measure"] == "nDCG@10"]
    c5 = tests[tests["measure"] == "C@5"].set_index(["system", "reference"])
    rows = [header("Comparación", "Diferencia (nDCG@10)", "$p_{Holm}$", "C@5")]
    for _, row in ndcg.iterrows():
        key = (row["system"], row["reference"])
        c = c5.loc[key]
        rows.append(cells(f"{names[row['system']]} frente a {names[row['reference']].lower() if row['reference'].startswith('qdrant') else names[row['reference']]}",
                          diff_ci(row), "$< 0{,}001$" if row["p_holm"] < 0.001 else num(row["p_holm"], 3),
                          f"{num(c['mean_system'], 3)} / {num(c['mean_reference'], 3)}"))
    return table("tab:res-posthoc",
                 f"Comparaciones complementarias: nDCG@10 con IC bootstrap del 95\\,\\% y Holm sobre "
                 f"{len(ndcg)} comparaciones ({int(ndcg['n'].iloc[0])} necesidades); C@5 del sistema y de la referencia",
                 "|>{\\raggedright\\arraybackslash}p{5.3cm}|c|c|c|", rows, small=True)


def aggregation() -> str:
    before, after = [json.loads((run / "config.json").read_text()) for run in AGGREGATION]
    n = after["queries"]

    def count(cfg: dict, key: str) -> str:
        return f"{round(cfg[key] * cfg['queries'])} ({num(cfg[key], 3)})"

    rows = [header("Medida", "Antes", "Después"),
            cells("Ruta y plantilla esperadas", count(before, "routingAccuracy"), count(after, "routingAccuracy")),
            cells("Respuesta exacta frente a la referencia", count(before, "answerExact"), count(after, "answerExact")),
            cells("Proporción media de filas cubiertas", num(before["meanCoverage"], 3), num(after["meanCoverage"], 3))]
    return table("tab:res-agregacion", f"Exactitud de la ruta de agregación ({n} consultas)", "|l|c|c|", rows)


def ragas() -> str:
    final = pd.read_csv(RAGAS_FINAL).set_index("queryId")
    local = pd.read_csv(RAGAS_LOCAL)
    # The local judge's CSV carries the raw output of failed rows on extra lines;
    # keep the scored answers only.
    local = local[local["queryId"].isin(final.index)].drop_duplicates("queryId").set_index("queryId")
    local["faithfulness"] = pd.to_numeric(local["faithfulness"], errors="coerce")
    groups = [("Todas", final.index)]
    groups += [(name, final.index[final["category"] == c]) for c, name in CATEGORIES]
    groups += [("Inglés", final.index[final["lang"] == "en"]), ("Español", final.index[final["lang"] == "es"])]
    rows = [header("Grupo", "$n$", "Fidelidad", "Relevancia", "Fidelidad, juez local")]
    for name, ids in groups:
        part = final.loc[ids]
        rows.append(cells(name, str(part["faithfulness"].notna().sum()), num(part["faithfulness"].mean(), 3),
                          num(part["answer_relevancy"].mean(), 3),
                          num(local.reindex(ids)["faithfulness"].mean(), 3)))
    return table("tab:res-pe2", "Fidelidad y relevancia de la respuesta (RAGAS), por categoría e idioma",
                 "|l|c|c|c|c|", rows)


def paired_p(diff: np.ndarray, seed: int = 42, permutations: int = 10_000) -> float:
    """Two-sided paired randomization test, as in metrics.py (fresh generator per test)."""
    rng = np.random.default_rng(seed)
    signs = rng.choice([-1.0, 1.0], size=(permutations, diff.size))
    return float((np.sum(np.abs((signs * diff).mean(axis=1)) >= abs(diff.mean())) + 1) / (permutations + 1))


def ragas_iterations() -> str:
    """E2: RAGAS with the final judge on the Iteration 1 and Iteration 2 answers, on the
    queries whose text did not change between the runs and that both scored."""
    def load(run: Path) -> pd.DataFrame:
        answers = pd.DataFrame([json.loads(l) for l in (run / "answers.jsonl").read_text().splitlines() if l.strip()])
        scores = pd.read_csv(run / "ragas-gpt-6-sol_reasoning_none_temperature_0.csv")
        return answers.set_index("queryId")[["question", "category", "lang"]].join(
            scores.set_index("queryId")[["faithfulness", "answer_relevancy"]])
    it1, it2 = load(GENERATE_ITER1), load(GENERATE)
    common = [q for q in it1.index if q in it2.index and it1.at[q, "question"] == it2.at[q, "question"]
              and pd.notna(it2.at[q, "faithfulness"]) and pd.notna(it1.at[q, "faithfulness"])]
    it1, it2 = it1.loc[common], it2.loc[common]
    groups = [("Todas", it1.index)] + [(name, it1.index[it1["category"] == c]) for c, name in CATEGORIES]
    groups += [("Inglés", it1.index[it1["lang"] == "en"]), ("Español", it1.index[it1["lang"] == "es"])]

    def cell(ids, metric: str) -> str:
        a, b = it1.loc[ids, metric], it2.loc[ids, metric]
        p = paired_p((b - a).to_numpy())
        p_text = "$< 0{,}001$" if p < 0.001 else num(p, 3)
        return f"{num(a.mean(), 3)} $\\rightarrow$ {num(b.mean(), 3)} ({p_text})"

    rows = [header("Grupo", "$n$", "Fidelidad", "Relevancia")]
    rows += [cells(name, str(len(ids)), cell(ids, "faithfulness"), cell(ids, "answer_relevancy")) for name, ids in groups]
    return table("tab:res-pe2-iteraciones",
                 "RAGAS con el juez final en las respuestas de la Iteración~1 y la Iteración~2: media de cada iteración "
                 f"y, entre paréntesis, $p$ de la prueba de aleatorización pareada sin ajustar ({len(common)} consultas "
                 "comunes)", "|l|c|c|c|", rows, small=True)


def latency_local() -> str:
    summaries = {key: json.loads((run / "summary.json").read_text())["local"] for key, run in LATENCY_LOCAL.items()}
    order = [("1", "qdrant"), ("1", "pgvector"), ("2", "qdrant"), ("2", "pgvector")]
    stages = [
        ("\\textit{Embedding} de la consulta", "embedMs"),
        ("Búsqueda densa", "denseMs"),
        ("BM25", "bm25Ms"),
        ("Fusión", "fuseMs"),
        ("Lectura de las ofertas", "fetchMs"),
        ("Reordenamiento", "rerankMs"),
        ("Contexto completo", "contextMs"),
    ]

    def cell(key: tuple[str, str], stage: str) -> str:
        values = summaries[key].get(stage)
        if values is None and stage == "denseMs":
            # Iteration 1 had a single retrieval step: the dense search.
            values = summaries[key].get("retrieveMs")
        if not values or not values["n"]:
            return "--"
        return f"{num(values['p50'], 1)} / {num(values['p95'], 1)}"

    rows = [
        "\\multirow{2}{*}{\\textbf{Etapa}} & \\multicolumn{2}{c|}{\\textbf{Iteración~1}} & "
        "\\multicolumn{2}{c|}{\\textbf{Iteración~2}} \\\\\n        \\cline{2-5}\n"
        "         & \\textbf{Qdrant} & \\textbf{pgvector} & \\textbf{Qdrant} & \\textbf{pgvector} \\\\",
    ]
    rows += [cells(name, *[cell(key, stage) for key in order]) for name, stage in stages]
    sizes = []
    for iteration in ("1", "2"):
        run = LATENCY_LOCAL[(iteration, "qdrant")]
        records = latency_records(run)
        # Queries with a context (the gated ones build none), times the repetitions.
        queries = records.loc[records["kind"] == "context", "queryId"].nunique()
        reps = json.loads((run / "config.json").read_text())["repetitions"]
        sizes.append(f"\\multicolumn{{2}}{{c|}}{{${queries} \\times {reps}$}}")
    rows.append("Consultas $\\times$ repeticiones & " + " & ".join(sizes) + " \\\\")
    return table("tab:res-pe3-local", "Latencia por etapa, mediana y percentil 95 en milisegundos", "|l|c|c|c|c|", rows,
                 small=True)


def latency_generation() -> str:
    data = {it: latency_records(run) for it, run in LATENCY_GENERATION.items()}
    data = {it: d[d["kind"] == "generation"] for it, d in data.items()}
    reps = int(data["2"].groupby("queryId").size().max())
    queries = data["2"]["queryId"].nunique()

    def cell(it: str, columns: list[str]) -> str:
        d = data[it]
        if any(c not in d for c in columns):
            return "no medida" if columns == ["classifyMs"] else "--"
        # Sums are taken per generation, not as a sum of medians.
        p50, p95 = p50_p95(d[columns].sum(axis=1) / 1000)
        return f"{num(p50, 2)} / {num(p95, 2)}"

    measures = [
        ("Clasificación", ["classifyMs"]),
        ("Contexto", ["contextMs"]),
        ("Primer \\textit{token} del generador (TTFT)", ["ttftMs"]),
        ("Generación completa", ["generationMs"]),
        ("Contexto + TTFT", ["contextMs", "ttftMs"]),
        ("Contexto + generación completa", ["contextMs", "generationMs"]),
        ("Clasificación + contexto + TTFT", ["classifyMs", "contextMs", "ttftMs"]),
        ("Clasificación + contexto + generación", ["classifyMs", "contextMs", "generationMs"]),
    ]
    rows = [header("Medida", "Iteración~1", "Iteración~2")]
    rows += [cells(name, cell("1", cols), cell("2", cols)) for name, cols in measures]
    return table("tab:res-pe3-generacion",
                 "Latencia de la clasificación y la generación, mediana y percentil 95 en segundos "
                 f"({queries} consultas $\\times$ {reps}, Qdrant)", "|l|c|c|", rows, small=True)


def ann_real() -> str:
    results = {r["system"]: r for r in json.loads((ANN_QUICK / "results.json").read_text())}
    config = json.loads((ANN_QUICK / "config.json").read_text())

    def pair(system: str) -> list[str]:
        r = results.get(system)
        return ["--", "--"] if r is None else [num(r["recallAtK"], 3), num(r["p50Ms"], 1)]

    rows = [
        "\\multirow{2}{*}{\\textbf{Modo}} & \\multicolumn{2}{c|}{\\textbf{pgvector}} & "
        "\\multicolumn{2}{c|}{\\textbf{Qdrant}} \\\\\n        \\cline{2-5}\n"
        "         & \\textbf{\\textit{Recall}} & \\textbf{p50 (ms)} & \\textbf{\\textit{Recall}} & \\textbf{p50 (ms)} \\\\",
        cells("Exacto", *pair("pg-exact"), *pair("qdrant-exact")),
        cells("Automático (decide el planificador)", *pair("pg-auto"), *pair("qdrant-auto")),
    ]
    for ef in config["efValues"]:
        rows.append(cells(f"HNSW, $ef_{{search}} = {ef}$", *pair(f"pg-hnsw-ef{ef}"), *pair(f"qdrant-hnsw-ef{ef}")))
    return table("tab:res-ann-real",
                 f"\\textit{{Recall}}@{config['k']} y latencia de la búsqueda vectorial sobre el corpus real "
                 f"({config['queries']} consultas, vectores multilingües)", "|l|c|c|c|c|", rows)


def bench_synthetic(ef: int = 64) -> str:
    bench = pd.read_csv(BENCH, keep_default_na=False)
    bench = bench[bench["ef"] == ef]
    exact = pd.DataFrame([json.loads(line) for line in BENCH_EXACT_FILTERED.read_text().splitlines() if line.strip()])
    exact = exact[exact["ef"] == ef]
    variants = [("pgvector", "off", "pgvector"), ("pgvector", "relaxed_order", "pgvector, barrido iterativo"),
                ("pgvector-exact", "", "pgvector, búsqueda exacta forzada"), ("qdrant", "n/a", "Qdrant")]
    scenarios = [("synth-100000", "none", "100.000, sin filtro"), ("synth-100000", "10pct", "100.000, filtro del 10\\,\\%"),
                 ("synth-500000", "none", "500.000, sin filtro"), ("synth-500000", "10pct", "500.000, filtro del 10\\,\\%"),
                 ("synth-500000", "1pct", "500.000, filtro del 1\\,\\%")]
    rows = [header("Datos y filtro", "Motor", "\\textit{Recall}", "p50", "Completitud")]
    for dataset, filt, title in scenarios:
        lines = []
        for engine, iterative, name in variants:
            if engine == "pgvector-exact":
                part = exact[(exact["dataset"] == dataset) & (exact["filter"] == filt)]
                if part.empty:
                    continue
                values = part[["recall", "p50_ms", "completeness"]].median()
            else:
                part = bench[(bench["dataset"] == dataset) & (bench["filter"] == filt) & (bench["engine"] == engine)
                             & (bench["iterative"] == iterative)]
                if part.empty or (filt == "none" and iterative == "relaxed_order"):
                    continue
                values = part.iloc[0]
            lines.append([name, num(values["recall"], 3), num(values["p50_ms"], 2), num(values["completeness"], 2)])
        block = [f"\\multirow{{{len(lines)}}}{{*}}{{{title}}} & " + " & ".join(lines[0]) + " \\\\"]
        block += ["         & " + " & ".join(line) + " \\\\" for line in lines[1:]]
        rows.append("\n        ".join(block))
    return table("tab:res-bench-sint",
                 f"\\textit{{Benchmark}} sintético con $ef_{{search}} = {ef}$: \\textit{{recall}}@10, latencia mediana (ms) "
                 "y completitud (mediana de tres corridas)", "|l|l|c|c|c|", rows, font="footnotesize")


# ---------------------------------------------------------------- final round (26-nov): e2 with two judges

def p_text(p: float) -> str:
    return "$< 0{,}001$" if p < 0.001 else num(p, 3)


JUDGES = [(FINAL_JUDGE, ANALYSIS, "GPT-6 Sol"), (ALT_JUDGE, ALT_ANALYSIS, "Claude Sonnet 5.5")]


def kappa_judges() -> str:
    """Validation agreement of the final and the alternative judge on the same 298 pairs."""
    rows = [header("Juez", "Acuerdo exacto", "$\\kappa$ binario", "$\\kappa$ ponderado")]
    for judge, _, name in JUDGES:
        val = kappa(judge)["validation"]
        rows.append(cells(name, num(val["exact_agreement"], 2),
                          f"{num(val['kappa_binary'], 3)} [{num(val['kappa_binary_ci95'][0], 3)}; "
                          f"{num(val['kappa_binary_ci95'][1], 3)}]",
                          f"{num(val['kappa_quadratic'], 3)} [{num(val['kappa_quadratic_ci95'][0], 3)}; "
                          f"{num(val['kappa_quadratic_ci95'][1], 3)}]"))
    n = kappa(FINAL_JUDGE)["validation"]["n"]
    return table("tab:res-kappa-jueces",
                 f"Acuerdo del juez final y del juez alternativo con las etiquetas humanas en los {n} pares de "
                 "validación, con IC bootstrap del 95\\,\\%", "|l|c|c|c|", rows, small=True)


# (file, system, reference, name): the comparisons whose conclusion the robustness table checks.
ROBUSTNESS = [
    ("significance", "qdrant-hybrid-rerank", "bm25", "Completa frente a BM25"),
    ("significance", "qdrant-hnsw", "bm25", "Denso frente a BM25"),
    ("ladder", "qdrant-hnsw", "qdrant-e5base", "multilingual-e5-base frente a e5-base-v2"),
    ("ladder", "pg-hnsw", "pg-exact", "pgvector HNSW frente a exacto"),
    ("ladder", "qdrant-hnsw", "pg-hnsw", "Qdrant frente a pgvector (HNSW)"),
    ("ladder", "qdrant-filtered", "qdrant-hnsw", "+ filtros"),
    ("ladder", "qdrant-hybrid", "qdrant-filtered", "+ híbrida"),
    ("ladder", "qdrant-hybrid-rerank", "qdrant-hybrid", "+ reordenamiento"),
    ("ladder", "qdrant-hybrid-rerank", "qdrant-hnsw", "Completa frente a denso"),
    ("posthoc", "qdrant-hybrid-rerank", "bm25-filtered", "Completa frente a BM25 + filtros"),
    ("posthoc", "qdrant-hybrid-rerank", "bm25-filtered-rerank", "Completa frente a BM25 + filtros + reord."),
    ("posthoc", "qdrant-filtered", "bm25-filtered", "Denso + filtros frente a BM25 + filtros"),
    ("posthoc", "qdrant-hybrid-rerank", "qdrant-filtered-rerank", "Completa frente a completa sin híbrida"),
    ("posthoc", "qdrant-hybrid-rerank", "qdrant-hybrid-rerank-nofilter", "Completa frente a completa sin filtros"),
]
FAMILY_NAMES = {"significance": "Frente a las líneas base", "ladder": "Escalera", "posthoc": "Comparaciones complementarias"}


def comparison(analysis: Path, family: str, system: str, reference: str) -> pd.Series:
    tests = pd.read_csv(analysis / f"{family}.csv")
    if family == "significance":
        tests = tests.rename(columns={"baseline": "reference"})
    if family == "ladder":
        tests = tests[tests["subset"] == "all"]
    tests = tests[tests["measure"] == "nDCG@10"].set_index(["system", "reference"])
    return tests.loc[(system, reference)]


def robustness_verdict(rows: list[pd.Series]) -> str:
    significant = [r["p_holm"] < 0.05 for r in rows]
    same_sign = len({np.sign(r["mean_diff"]) for r in rows}) == 1
    if all(significant) and same_sign:
        return "Ambos"
    if not any(significant):
        return "Ninguno"
    return "Uno"


def robustness() -> str:
    """The pre-registered and complementary nDCG@10 comparisons with each judge (Holm within each judge's
    family, as in metrics.py); only what holds with both judges is claimed (Section 4.5)."""
    rows = [header("Comparación", "GPT-6 Sol", "Claude Sonnet 5.5", "Significativa con")]
    family_now = None
    for family, system, reference, name in ROBUSTNESS:
        if family != family_now:
            rows.append(f"\\multicolumn{{4}}{{|l|}}{{\\textit{{{FAMILY_NAMES[family]}}}}} \\\\")
            family_now = family
        results = [comparison(analysis, family, system, reference) for _, analysis, _ in JUDGES]
        rows.append(cells(name, *[f"{signed(r['mean_diff'])} ({p_text(r['p_holm'])})" for r in results],
                          robustness_verdict(results)))
    needs = int(comparison(ANALYSIS, "ladder", "qdrant-filtered", "qdrant-hnsw")["n"])
    return table("tab:res-robustez",
                 "Diferencia de nDCG@10 con cada juez y, entre paréntesis, $p_{Holm}$ dentro de la familia de "
                 f"pruebas de cada juez ({needs} necesidades)",
                 "|>{\\raggedright\\arraybackslash}p{5.0cm}|c|c|c|", rows, font="footnotesize")


FACTORIAL_EFFECTS = [("F", "Filtros (F)"), ("H", "Híbrida (H)"), ("R", "Reordenamiento (R)"),
                     ("FxH", "F $\\times$ H"), ("FxR", "F $\\times$ R"), ("HxR", "H $\\times$ R"),
                     ("FxHxR", "F $\\times$ H $\\times$ R")]


def factorial() -> str:
    effects = [pd.read_csv(analysis / "factorial.csv").set_index("effect") for _, analysis, _ in JUDGES]
    rows = [header("Efecto", "GPT-6 Sol", "$p_{Holm}$", "Claude Sonnet 5.5", "$p_{Holm}$")]
    for effect, name in FACTORIAL_EFFECTS:
        line = []
        for data in effects:
            row = data.loc[effect]
            line += [f"{signed(row['estimate'])} [{signed(row['ci_low'])}; {signed(row['ci_high'])}]",
                     p_text(row["p_holm"])]
        rows.append(cells(name, *line))
    needs = int(effects[0]["needs"].iloc[0])
    return table("tab:res-factorial",
                 "Diseño factorial $2^3$ de filtros, búsqueda híbrida y reordenamiento: efectos principales e "
                 f"interacciones en nDCG@10, con IC bootstrap del 95\\,\\% ({needs} necesidades)",
                 "|l|c|c|c|c|", rows, font="footnotesize")


def factorial_cells() -> str:
    data = [pd.read_csv(analysis / "factorial-cells.csv").set_index("cell") for _, analysis, _ in JUDGES]
    names = {"D": "Ninguno (denso)", "F": "F", "H": "H", "R": "R", "FH": "F + H", "FR": "F + R",
             "HR": "H + R", "FHR": "F + H + R (completa)"}
    rows = [header("Componentes", "Sistema", "GPT-6 Sol", "Claude Sonnet 5.5")]
    for cell in data[0].index:
        rows.append(cells(names.get(cell, cell), f"\\texttt{{{data[0].at[cell, 'system']}}}",
                          *[num(d.at[cell, "mean"], 3) for d in data]))
    return table("tab:res-factorial-celdas", "nDCG@10 de las ocho celdas del diseño factorial con cada juez",
                 "|l|l|c|c|", rows, font="footnotesize\\setlength{\\tabcolsep}{4pt}")


BM25_K1 = ["0.9", "1.2", "1.6"]
BM25_B = ["0.4", "0.75", "0.9"]


def bm25_name(filtered: bool, k1: str, b: str) -> str:
    base = "bm25-filtered" if filtered else "bm25"
    # The defaults (k1 = 1.2, b = 0.75) are the systems of the pre-registered run.
    return base if (k1, b) == ("1.2", "0.75") else f"{base}-k{k1}-b{b}"


def bm25_grid() -> str:
    data = summary()
    values = {(f, k1, b): data.at[("all", bm25_name(f, k1, b)), "nDCG@10"]
              for f in (False, True) for k1 in BM25_K1 for b in BM25_B}
    best = {f: max((v, key) for key, v in values.items() if key[0] == f)[1] for f in (False, True)}

    def cell(key) -> str:
        text = num(values[key], 3)
        if key == best[key[0]]:
            text = f"\\textbf{{{text}}}"
        if key[1:] == ("1.2", "0.75"):
            text = f"\\underline{{{text}}}"
        return text

    rows = ["\\multirow{2}{*}{\\textbf{$k_1$}} & \\multicolumn{3}{c|}{\\textbf{BM25}} & "
            "\\multicolumn{3}{c|}{\\textbf{BM25 + filtros}} \\\\\n        \\cline{2-7}\n"
            "         & " + " & ".join(f"\\textbf{{$b = {b.replace('.', '{,}')}$}}" for b in BM25_B * 2) + " \\\\"]
    for k1 in BM25_K1:
        rows.append(cells(k1.replace(".", "{,}"), *[cell((f, k1, b)) for f in (False, True) for b in BM25_B]))
    return table("tab:res-bm25-rejilla",
                 "Sensibilidad de BM25 a $k_1$ y $b$: nDCG@10 en el conjunto de prueba (subrayado, los valores por "
                 f"defecto; en negrita, el mejor de cada bloque; {needs_count()} necesidades)",
                 "|c|c|c|c|c|c|c|", rows, small=True)


def need_mean(system: str, measure, qrels: Path) -> float:
    """Mean over information needs of one ir_measures measure, scored as metrics.py does (a query without
    results scores 0)."""
    import ir_measures
    from metrics import load_queries
    queries = load_queries(RETRIEVE)
    run = list(ir_measures.read_trec_run(str(RETRIEVE / f"{system}.trec")))
    scores = {m.query_id: m.value for m in ir_measures.iter_calc([measure], list(ir_measures.read_trec_qrels(str(qrels))), run)}
    values = pd.Series([scores.get(q, 0.0) for q in queries.index], index=queries.index)
    return float(values.groupby(queries["infoNeedId"]).mean().mean())


def iteration1() -> str:
    """The real Iteration 1 retrieval (e5-base-v2, 15 chunks, cosine >= 0.5, at most 5 jobs) next to the dense
    system that approximated it and the final configuration. It returns at most 5 jobs, so the cut-off 10
    measures penalise it: nDCG@5 and P@5 compare it fairly."""
    from ir_measures import nDCG
    data = summary()
    qrels = RETRIEVE / f"qrels.{FINAL_JUDGE}.txt"
    systems = [("qdrant-e5base-it1", "Iteración~1 (regla real)"),
               ("qdrant-e5base", "Denso, e5-base-v2"),
               ("qdrant-hybrid-rerank", "Iteración~2 (completa)")]
    rows = [header("Sistema", "Ofertas", "P@5", "nDCG@5", "nDCG@10", "MRR", "C@5")]
    for system, name in systems:
        lines = [l.split()[0] for l in (RETRIEVE / f"{system}.trec").read_text().splitlines() if l.strip()]
        per_query = len(lines) / json.loads((RETRIEVE / "config.json").read_text())["queries"]
        rows.append(cells(name, num(per_query, 1), num(data.at[("all", system), "P@5"], 3),
                          num(need_mean(system, nDCG @ 5, qrels), 3), num(data.at[("all", system), "nDCG@10"], 3),
                          num(data.at[("all", system), "MRR"], 3), num(data.at[("all", system), "C@5"], 3)))
    return table("tab:res-iteracion1",
                 f"Recuperación real de la Iteración~1 frente a la aproximación anterior (denso con e5-base-v2) y a la "
                 f"Iteración~2 ({needs_count()} "
                 "necesidades, juez final; ofertas devueltas por consulta)", "|l|c|c|c|c|c|c|", rows, small=True)


HUMAN_NAMES = {
    "qdrant-hybrid-rerank": "completa", "qdrant-hybrid": "híbrida con filtros",
    "qdrant-filtered-rerank": "denso + filtros + reord.", "qdrant-filtered": "denso + filtros",
    "bm25-filtered-rerank": "BM25 + filtros + reord.", "bm25-filtered": "BM25 + filtros",
    "qdrant-rerank-nofilter": "denso + reord.", "qdrant-hnsw": "denso", "bm25": "BM25",
}


def human_check() -> str:
    """A5: condensed-list nDCG@10 with the human labels only (validation sample) against the same pairs graded
    by the judge, so the reranker's gain is measured without an LLM judge."""
    data = pd.read_csv(HUMAN_CHECK / "comparisons.csv")
    data = data[data["sample"] == "validation"]
    human = data[data["labels"] == "human"].set_index(["system", "reference"])
    judge = data[data["labels"] == "judge"].set_index(["system", "reference"])
    rows = [header("Comparación", "$n$", "Etiquetas humanas", "Juez, mismos pares")]
    for key, row in human.iterrows():
        j = judge.loc[key]
        name = HUMAN_NAMES[key[0]]
        rows.append(cells(f"{name[0].upper() + name[1:]} frente a {HUMAN_NAMES[key[1]]}", str(int(row["needs"])),
                          f"{signed(row['diff'])} [{signed(row['ci_low'])}; {signed(row['ci_high'])}] ({p_text(row['p'])})",
                          f"{signed(j['diff'])} ({p_text(j['p'])})"))
    pairs = json.loads((HUMAN_CHECK / "report.json").read_text())["validation"]["pairs"]
    return table("tab:res-verificacion-humana",
                 "nDCG@10 de lista condensada con las etiquetas humanas de los "
                 f"{pairs} pares de validación y con las del juez en los mismos pares: diferencia, IC bootstrap del "
                 "95\\,\\% y, entre paréntesis, $p$ sin ajustar ($n$, necesidades)",
                 "|>{\\raggedright\\arraybackslash}p{4.6cm}|c|c|c|", rows, font="footnotesize")


def load_test() -> str:
    levels = json.loads((LOAD / "summary.json").read_text())["levels"]
    rows = [header("Trabajadores simultáneos", "Consultas por segundo", "p50 (ms)", "p95 (ms)")]
    for level in levels:
        rows.append(cells(str(level["workers"]), num(level["queriesPerSecond"], 2), thousands(round(level["p50Ms"])),
                          thousands(round(level["p95Ms"]))))
    requests = levels[0]["requests"]
    return table("tab:res-carga",
                 f"Construcción del contexto bajo carga: {requests} solicitudes por nivel con la configuración "
                 "completa, Qdrant y la GPU del equipo de evaluación", "|c|c|c|c|", rows, small=True)


RAGAS_CSV = "ragas-gpt-6-sol_reasoning_none_temperature_0.csv"
CONTEXT_METRICS = [("faithfulness", "Fidelidad"), ("context_relevance", "Relevancia del contexto"),
                   ("context_precision", "Precisión del contexto"), ("answer_relevancy", "Relevancia de la respuesta")]


def answers_with_scores(run: Path) -> pd.DataFrame:
    answers = pd.DataFrame([json.loads(l) for l in (run / "answers.jsonl").read_text().splitlines() if l.strip()])
    scores = pd.read_csv(run / RAGAS_CSV).set_index("queryId")
    data = answers.set_index("queryId")[["question"]].join(scores.drop(columns=["category", "lang"]))
    compliance = run / "sources-compliance.csv"
    if compliance.exists():
        data = data.join(pd.read_csv(compliance).set_index("queryId")[["c5"]])
    return data


def context_metrics() -> str:
    """A7: the four RAGAS metrics on the Iteration 1 and Iteration 2 answers, overall and on the queries with an
    expected filter (same text in both runs), where Iteration 1 broke the constraints (A4). Within Iteration 1,
    the answers whose sources mostly break the constraint (C@5 < 0.5) against the rest, and Pearson's r between
    each metric and the sources' C@5."""
    it1, it2 = answers_with_scores(GENERATE_ITER1), answers_with_scores(GENERATE)
    common = [q for q in it1.index if q in it2.index and it1.at[q, "question"] == it2.at[q, "question"]
              and pd.notna(it1.at[q, "faithfulness"]) and pd.notna(it2.at[q, "faithfulness"])]
    constrained = [q for q in common if pd.notna(it1.at[q, "c5"]) and pd.notna(it2.at[q, "c5"])]
    low = [q for q in constrained if it1.at[q, "c5"] < 0.5]
    high = [q for q in constrained if it1.at[q, "c5"] >= 0.5]
    rows = ["\\multirow{2}{*}{\\textbf{Medida}} & \\multicolumn{2}{c|}{\\textbf{Todas}} & "
            "\\multicolumn{2}{c|}{\\textbf{Con restricción}} & \\multicolumn{3}{c|}{\\textbf{It.~1, con restricción, por C@5}} \\\\\n"
            "        \\cline{2-8}\n"
            "         & \\textbf{It.~1} & \\textbf{It.~2} & \\textbf{It.~1} & \\textbf{It.~2} & "
            f"\\textbf{{$<$ 0,5 ({len(low)})}} & \\textbf{{$\\geq$ 0,5 ({len(high)})}} & \\textbf{{$r$}} \\\\"]
    rows.append(cells("C@5 de las fuentes", "--", "--", num(it1.loc[constrained, "c5"].mean(), 3),
                      num(it2.loc[constrained, "c5"].mean(), 3), num(it1.loc[low, "c5"].mean(), 3),
                      num(it1.loc[high, "c5"].mean(), 3), "--"))
    for metric, name in CONTEXT_METRICS:
        r = it1.loc[constrained, [metric, "c5"]].corr().iloc[0, 1]
        rows.append(cells(name, num(it1.loc[common, metric].mean(), 3), num(it2.loc[common, metric].mean(), 3),
                          num(it1.loc[constrained, metric].mean(), 3), num(it2.loc[constrained, metric].mean(), 3),
                          num(it1.loc[low, metric].mean(), 3), num(it1.loc[high, metric].mean(), 3),
                          f"${num(r, 2)}$"))
    return table("tab:res-pe2-contexto",
                 f"Métricas de RAGAS (juez final) en las {len(common)} consultas comunes a las dos iteraciones y en las "
                 f"{len(constrained)} con una restricción esperada; C@5 de las fuentes, sin juez",
                 "|l|c|c|c|c|c|c|c|", rows, font="footnotesize\\setlength{\\tabcolsep}{4pt}")


def rung_run(rung: str) -> Path | None:
    matches = sorted(RUNS.glob(f"*-generate-test-{RUNG_SUFFIX[rung]}"))
    return matches[-1] if matches else None


def rungs() -> str | None:
    """A6: faithfulness and context relevance of the answers generated at each rung of the ladder (same
    generator, temperature 0), with the paired test between consecutive rungs. Skipped until every rung has
    its RAGAS file."""
    runs = {rung: rung_run(rung) for rung, _ in RUNGS}
    if any(run is None or not (run / RAGAS_CSV).exists() for run in runs.values()):
        return None
    data = {rung: answers_with_scores(run) for rung, run in runs.items()}
    metrics = [("faithfulness", "Fidelidad"), ("context_relevance", "Relevancia del contexto")]
    scored = [q for q in data["full"].index
              if all(q in d.index and all(pd.notna(d.at[q, m]) for m, _ in metrics) for d in data.values())]
    constrained = [q for q in scored if all(pd.notna(d.at[q, "c5"]) for d in data.values())]
    groups = [scored, constrained]
    rows = ["\\multirow{2}{*}{\\textbf{Peldaño}} & "
            f"\\multicolumn{{2}}{{c|}}{{\\textbf{{Todas ({len(scored)})}}}} & "
            f"\\multicolumn{{3}}{{c|}}{{\\textbf{{Con restricción ({len(constrained)})}}}} \\\\\n"
            "        \\cline{2-6}\n"
            "         & \\textbf{Fidelidad} & \\textbf{Rel. contexto} & \\textbf{Fidelidad} & "
            "\\textbf{Rel. contexto} & \\textbf{C@5} \\\\"]

    def cell(rung: str, reference: str | None, ids: list[str], metric: str) -> str:
        text = num(data[rung].loc[ids, metric].mean(), 3)
        if reference is not None:
            diff = (data[rung].loc[ids, metric] - data[reference].loc[ids, metric]).to_numpy()
            text += f" ({p_text(paired_p(diff))})"
        return text

    previous = None
    short = {"full": "+ reord. (completa)"}
    for rung, name in RUNGS:
        name = short.get(rung, name)
        line = [cell(rung, previous, ids, metric) for ids in groups for metric, _ in metrics]
        line.append(num(data[rung].loc[constrained, "c5"].mean(), 3))
        rows.append(cells(name, *line))
        previous = rung

    def total(ids: list[str], metric: str) -> str:
        diff = (data["full"].loc[ids, metric] - data["D"].loc[ids, metric]).to_numpy()
        return f"{signed(diff.mean())} ({p_text(paired_p(diff))})"

    rows.append(cells("Completa $-$ denso", *[total(ids, metric) for ids in groups for metric, _ in metrics],
                      signed(data["full"].loc[constrained, "c5"].mean() - data["D"].loc[constrained, "c5"].mean())))
    return table("tab:res-pe2-peldanos",
                 "Fidelidad y relevancia del contexto (RAGAS, juez final) de las respuestas generadas en cada peldaño, "
                 "en todas las respuestas puntuadas y en las que tienen una restricción esperada, con el C@5 de sus "
                 "fuentes; entre paréntesis, $p$ de la prueba pareada frente al peldaño anterior, sin ajustar",
                 "|l|c|c|c|c|c|", rows, font="footnotesize\\setlength{\\tabcolsep}{3pt}")


# A9: price of the generator model on Groq, USD per million tokens (input, output), from the "Preview Models"
# table of https://console.groq.com/docs/models, consulted on 2026-11-26.
GROQ_PRICE = (0.80, 4.00)
LLM_TOKENS = GENERATE / "llm-tokens.csv"


def llm_costs() -> pd.DataFrame:
    """Tokens of each query's calls (llm_costs.py, validated against Groq's usage report) and their price."""
    data = pd.read_csv(LLM_TOKENS)
    for call in ("classifier", "generation"):
        data[f"{call}_usd"] = (data[f"{call}_in"] * GROQ_PRICE[0] + data[f"{call}_out"] * GROQ_PRICE[1]) / 1e6
    data["total_usd"] = data["classifier_usd"] + data["generation_usd"]
    return data


def cost() -> str:
    data = llm_costs()
    rows = [header("Llamada", "Consultas", "Entrada", "Salida", "USD por llamada")]
    for call, name in [("classifier", "Clasificación"), ("generation", "Generación")]:
        made = data[data[f"{call}_in"] > 0]
        rows.append(cells(name, str(len(made)), thousands(round(made[f"{call}_in"].mean())),
                          thousands(round(made[f"{call}_out"].mean())), num(made[f"{call}_usd"].mean(), 5)))
    rows.append(cells("Por consulta (media de todas)", str(len(data)),
                      thousands(round((data["classifier_in"] + data["generation_in"]).mean())),
                      thousands(round((data["classifier_out"] + data["generation_out"]).mean())),
                      num(data["total_usd"].mean(), 5)))
    return table("tab:res-costo",
                 "\\textit{Tokens} medios de entrada y de salida y costo del modelo de lenguaje por consulta en la "
                 "Iteración~2 "
                 f"(\\texttt{{qwen/qwen3.8-27b}} en Groq, {num(GROQ_PRICE[0], 2)} y {num(GROQ_PRICE[1], 2)} USD por "
                 "millón de \\textit{tokens} de entrada y de salida)", "|l|c|c|c|c|", rows, small=True)


# ---------------------------------------------------------------- key figures of the prose

DATASET = Path("evaluation/datasets/queries.v2.draft.jsonl")
# The retrieval run with the 13 systems (before the final round), to measure what the e2 pool added.
E1_RUN = RUNS / "2026-11-17T01-31-32-1a7ec43-dirty-retrieve-test-e1"


def pool_pairs(run: Path) -> set[tuple[str, str]]:
    """(information need, job) pairs of a run's judged pool."""
    rows = [json.loads(l) for l in (run / "pool.jsonl").read_text().splitlines() if l.strip()]
    return {(r["infoNeedId"], r["jobId"]) for r in rows}


def need_grades(run: Path, judge: str) -> dict[tuple[str, str], int]:
    """The judge's grade of every pooled (need, job) pair; the qrels repeat it for each query of the need."""
    lines = [l for l in (run / "queries.jsonl").read_text().splitlines() if l.strip() and not l.startswith("//")]
    need_of = {q["id"]: q.get("infoNeedId") for q in map(json.loads, lines)}
    grades = {}
    for line in (run / f"qrels.{judge}.txt").read_text().splitlines():
        if line.strip():
            query, _, job, grade = line.split()
            grades[(need_of[query], job)] = int(grade)
    return {pair: grades[pair] for pair in pool_pairs(run)}
RAGAS_REVIEW = GENERATE / "ragas-review-report.json"


def cifras() -> str:
    """\\newcommand for the figures the prose repeats (abstract, Introduction, Discussion,
    Conclusions), from the same files as the tables. Each decimal figure comes in three
    variants: <name> (as in the tables), <name>Dos (two decimals) and <name>En (two
    decimals, decimal point, for the abstract); differences also have <name>EnTres (three
    decimals, English). Spanish differences carry their sign and are wrapped in
    \\ensuremath; English variants are wrapped in \\mbox, because Spanish babel turns
    the decimal point into a comma in math mode. Both work in text and in math."""
    data = summary()
    steps = pd.read_csv(ANALYSIS / "ladder.csv").set_index(["measure", "system", "reference", "subset"])
    tests = pd.read_csv(ANALYSIS / "significance.csv").set_index(["measure", "system", "baseline"])
    defs: list[tuple[str, str, str]] = []  # (name, value, comment)

    def plain(name: str, value: float, decimals: int, comment: str, short: int | None = 2) -> None:
        defs.append((name, num(value, decimals), comment))
        if short is not None:
            defs.append((name + "Dos", num(value, short), comment + ", dos decimales"))
            defs.append((name + "En", f"\\mbox{{{num(value, short).replace('{,}', '.')}}}", comment + ", inglés"))

    def diff(name: str, value: float, comment: str, ci: tuple[float, float] | None = None, short: bool = False) -> None:
        sign = lambda v, d: (lambda t: t if t.startswith("-") else "+" + t)(num(v, d))
        defs.append((name, f"\\ensuremath{{{sign(value, 3)}}}", comment))
        if ci is not None:
            defs.append((name + "IC", f"\\ensuremath{{{sign(value, 3)}}} [\\ensuremath{{{sign(ci[0], 3)}}}; "
                                      f"\\ensuremath{{{sign(ci[1], 3)}}}]", comment + ", con IC del 95 %"))
        if short:
            defs.append((name + "Dos", f"\\ensuremath{{{sign(value, 2)}}}", comment + ", dos decimales"))
            defs.append((name + "En", f"\\mbox{{{sign(value, 2).replace('{,}', '.')}}}", comment + ", inglés"))
            defs.append((name + "EnTres", f"\\mbox{{{sign(value, 3).replace('{,}', '.')}}}",
                         comment + ", tres decimales, inglés"))

    def count(name: str, value: int, comment: str) -> None:
        defs.append((name, thousands(value), comment))
        if value >= 1000:
            defs.append((name + "En", f"\\mbox{{{value:,}}}", comment + ", inglés"))

    def ndcg(group: str, system: str) -> float:
        return data.at[(group, system), "nDCG@10"]

    # PE1, nDCG@10 over the 60 needs.
    for name, system in [("Completa", "qdrant-hybrid-rerank"), ("BM", "bm25"), ("Denso", "qdrant-hnsw"),
                         ("Ilike", "ilike"), ("Filtros", "qdrant-filtered"), ("Hibrida", "qdrant-hybrid"),
                         ("BMFiltros", "bm25-filtered"), ("BMFiltrosReord", "bm25-filtered-rerank"),
                         ("CompletaSinHibrida", "qdrant-filtered-rerank"),
                         ("CompletaSinFiltros", "qdrant-hybrid-rerank-nofilter")]:
        plain(f"cNdcg{name}", ndcg("all", system), 3, f"nDCG@10, {system}")
    row = tests.loc[("nDCG@10", "qdrant-hybrid-rerank", "bm25")]
    diff("cDifCompletaBM", row["mean_diff"], "completa frente a BM25", (row["ci95_low"], row["ci95_high"]))
    diff("cDifDensoBM", tests.loc[("nDCG@10", "qdrant-hnsw", "bm25"), "mean_diff"], "denso Qdrant HNSW frente a BM25")
    for name, system, reference in [("Filtros", "qdrant-filtered", "qdrant-hnsw"),
                                    ("Hibrida", "qdrant-hybrid", "qdrant-filtered"),
                                    ("Reord", "qdrant-hybrid-rerank", "qdrant-hybrid"),
                                    ("CompletaDenso", "qdrant-hybrid-rerank", "qdrant-hnsw")]:
        row = steps.loc[("nDCG@10", system, reference, "all")]
        diff(f"cDif{name}", row["mean_diff"], f"escalera: {system} frente a {reference}",
             (row["ci95_low"], row["ci95_high"]), short=name != "Hibrida")
    diff("cDifFiltrosRestr", ndcg("category=constraint", "qdrant-filtered") - ndcg("category=constraint", "qdrant-hnsw"),
         "filtros en las consultas con restricciones (diferencia de medias)")
    # Constraint compliance in the top 5 (needs with constraints).
    for name, system in [("Denso", "qdrant-hnsw"), ("Filtros", "qdrant-filtered"), ("Completa", "qdrant-hybrid-rerank"),
                         ("CompletaSinFiltros", "qdrant-hybrid-rerank-nofilter"), ("BM", "bm25")]:
        plain(f"cCumpl{name}", data.at[("all", system), "C@5"], 3, f"C@5, {system}")
    # Language: Spanish queries and their English counterparts.
    plain("cNdcgCompletaEs", ndcg("lang=es", "qdrant-hybrid-rerank"), 3, "nDCG@10 en español, completa")
    plain("cNdcgBMEs", ndcg("lang=es", "bm25"), 3, "nDCG@10 en español, BM25")
    plain("cNdcgBMEnParalela", ndcg("lang=en-parallel", "bm25"), 3, "nDCG@10 de las contrapartes en inglés, BM25")
    plain("cNdcgBMFiltrosReordEnParalela", ndcg("lang=en-parallel", "bm25-filtered-rerank"), 3,
          "nDCG@10 de las contrapartes en inglés, BM25 + filtros + reordenamiento")
    # Counts of the retrieval run.
    config = json.loads((RETRIEVE / "config.json").read_text())
    ilike_answered = {line.split()[0] for line in (RETRIEVE / "ilike.trec").read_text().splitlines() if line.strip()}
    count("cOfertas", config["corpus"]["jobs"], "ofertas del corpus congelado")
    count("cConsultasPrueba", sum(1 for l in DATASET.read_text().splitlines() if l.strip() and not l.startswith("//")),
          "consultas del conjunto de prueba")
    count("cConsultasRecuperacion", config["queries"], "consultas de recuperación")
    count("cNecesidades", needs_count(), "necesidades de información")
    count("cIlikeVacias", config["queries"] - len(ilike_answered), "consultas sin resultados con ILIKE")
    count("cParesJuzgados", len(pool_pairs(RETRIEVE)), "pares juzgados por el juez final (agrupamiento e2)")
    count("cSistemas", len(PE1_SYSTEMS) + len(POST_HOC_SYSTEMS), "sistemas de la corrida final y complementarios")
    count("cSistemasEdos", len(list(RETRIEVE.glob("*.trec"))), "sistemas de la corrida e2")
    # The pool, from the final run's 9 systems to e2: sizes, new pairs and the new relevant jobs.
    original, e1, e2 = pool_pairs(KAPPA_RUN), pool_pairs(E1_RUN), pool_pairs(RETRIEVE)
    count("cParesOriginal", len(original), "pares del agrupamiento de los nueve sistemas de la corrida final")
    count("cParesNuevosEuno", len(e1 - original), "pares que agregaron los cuatro sistemas complementarios (e1)")
    count("cParesNuevosEdos", len(e2 - e1), "pares que agregaron los sistemas de la ronda final (e2)")
    grades = need_grades(RETRIEVE, FINAL_JUDGE)
    new_relevant = [k for k in e2 - e1 if grades[k] >= 2]
    count("cRelevantesNuevasEdos", len(new_relevant), "ofertas relevantes nuevas en e2")
    count("cNecesidadesRelevantesNuevasEdos", len({need for need, _ in new_relevant}),
          "necesidades con relevantes nuevas en e2")
    for grade, name in [(3, "Tres"), (2, "Dos"), (1, "Uno"), (0, "Cero")]:
        defs.append((f"cEtiqueta{name}", num(100 * sum(g == grade for g in grades.values()) / len(grades), 1),
                     f"porcentaje de pares con etiqueta {grade} (juez final, e2)"))
    relevant = pd.Series({need: 0 for need, _ in grades}) + pd.Series(
        [need for (need, _), g in grades.items() if g >= 2]).value_counts()
    relevant = relevant.fillna(0)
    plain("cRelevantesMedia", relevant.mean(), 1, "ofertas relevantes por necesidad, media", None)
    count("cRelevantesMin", int(relevant.min()), "ofertas relevantes por necesidad, mínimo")
    count("cRelevantesMax", int(relevant.max()), "ofertas relevantes por necesidad, máximo")
    count("cNecesidadesMenosDiez", int((relevant < 10).sum()), "necesidades con menos de 10 relevantes")
    count("cNecesidadesMenosCinco", int((relevant < 5).sum()), "necesidades con menos de 5 relevantes")
    plain("cTechoPCinco", (relevant.clip(upper=5) / 5).mean(), 2, "techo de P@5", None)
    plain("cTechoPDiez", (relevant.clip(upper=10) / 10).mean(), 2, "techo de P@10", None)
    # How much the e2 pool moved the 13 systems of e1 (it only adds relevant jobs to the ideal ranking).
    before = pd.read_csv(E1_RUN / f"analysis-qrels.{FINAL_JUDGE}" / "summary.csv").set_index(["group", "system"])
    shared = [s for s in dict(PE1_SYSTEMS) | dict(POST_HOC_SYSTEMS)]
    change = max(abs(data.at[("all", s), "nDCG@10"] - before.at[("all", s), "nDCG@10"]) for s in shared)
    plain("cCambioMaxEdos", change, 4, "mayor cambio de nDCG@10 de los 13 sistemas de e1 con el agrupamiento e2", None)
    # The alternative judge (robustness, Section 6.3): its level and how it orders the e2 systems.
    alt_grades = need_grades(RETRIEVE, ALT_JUDGE)
    defs.append(("cEtiquetaCeroAlt", num(100 * sum(g == 0 for g in alt_grades.values()) / len(alt_grades), 1),
                 "porcentaje de pares con etiqueta 0 (juez alternativo, e2)"))
    alt = pd.read_csv(ALT_ANALYSIS / "summary.csv").set_index(["group", "system"])
    systems = sorted({s for g, s in data.index if g == "all"})
    final_ndcg = pd.Series([data.at[("all", s), "nDCG@10"] for s in systems])
    alt_ndcg = pd.Series([alt.at[("all", s), "nDCG@10"] for s in systems])
    plain("cSpearmanJueces", final_ndcg.rank().corr(alt_ndcg.rank()), 3,
          "correlación de Spearman entre el nDCG@10 de los sistemas de e2 con los dos jueces", None)
    # A9: money per query and per thousand queries of the generator model.
    costs = llm_costs()
    defs.append(("cUsdMilConsultas", num(1000 * costs["total_usd"].mean(), 2),
                 "USD por cada mil consultas (clasificación y generación, Iteración 2)"))
    defs.append(("cPctCostoGeneracion", num(100 * costs["generation_usd"].sum() / costs["total_usd"].sum(), 0),
                 "porcentaje del costo que corresponde a la generación"))
    defs.append(("cPctCostoSalida", num(100 * (costs["classifier_out"] + costs["generation_out"]).sum() * GROQ_PRICE[1]
                                        / (1e6 * costs["total_usd"].sum()), 0),
                 "porcentaje del costo que corresponde a los tokens de salida"))
    # A5: judge-human disagreement on the labeled jobs the reranker moves up or down.
    moves = pd.read_csv(HUMAN_CHECK / "disagreement.csv")
    moves = moves[moves["sample"] == "validation"].set_index("move")
    for move, name in [("promoted", "Sube"), ("demoted", "Baja")]:
        count(f"cCasos{name}", int(moves.at[move, "pairs"]), f"ofertas etiquetadas que el reordenador {name.lower()}")
        defs.append((f"cSoloJuez{name}", num(100 * moves.at[move, "judge_only"], 1),
                     f"% relevante para el juez y no para el humano, ofertas que el reordenador {name.lower()}"))
        defs.append((f"cSoloHumano{name}", num(100 * moves.at[move, "human_only"], 1),
                     f"% relevante para el humano y no para el juez, ofertas que el reordenador {name.lower()}"))
    # Judge.
    final, local = kappa(FINAL_JUDGE), kappa("localhost_11434_llama3.1_8b")
    val = final["validation"]
    plain("cKappaBin", val["kappa_binary"], 3, "kappa binario del juez final en validación")
    low, high = val["kappa_binary_ci95"]
    defs.append(("cKappaBinIC", f"{num(val['kappa_binary'], 3)} [{num(low, 3)}; {num(high, 3)}]",
                 "kappa binario del juez final con IC del 95 %"))
    plain("cKappaLocal", local["validation"]["kappa_binary"], 3, "kappa binario del juez local en validación", None)
    count("cParesValidacion", val["n"], "pares de validación")
    count("cParesCalibracion", final["calibration"]["n"], "pares de calibración")
    # PE2: faithfulness of the final configuration and its human check.
    ragas_final = pd.read_csv(RAGAS_FINAL)
    plain("cFidelidad", ragas_final["faithfulness"].mean(), 3, "fidelidad media, juez final")
    review = json.loads(RAGAS_REVIEW.read_text())
    plain("cFidelidadHumana", review["human_mean"], 3, "fidelidad media de la verificación humana", None)
    count("cRespuestasRevisadas", review["n_answers"], "respuestas de la verificación humana")
    # PE3: Iteration 2, Qdrant, medians.
    local_summary = json.loads((LATENCY_LOCAL[("2", "qdrant")] / "summary.json").read_text())["local"]
    defs.append(("cMsReord", num(local_summary["rerankMs"]["p50"], 0), "mediana del reordenamiento (ms)"))
    defs.append(("cMsContexto", num(local_summary["contextMs"]["p50"], 0), "mediana del contexto completo (ms)"))
    generation = latency_records(LATENCY_GENERATION["2"])
    generation = generation[generation["kind"] == "generation"]
    first_token = p50_p95(generation[["classifyMs", "contextMs", "ttftMs"]].sum(axis=1) / 1000)[0]
    defs.append(("cSegPrimerToken", num(first_token, 2), "mediana clasificación + contexto + TTFT (s)"))
    # PE4: 500,000 vectors, 1 % filter, ef_search = 64.
    bench = pd.read_csv(BENCH, keep_default_na=False)
    hard = bench[(bench["dataset"] == "synth-500000") & (bench["filter"] == "1pct")]
    qdrant = hard[(hard["engine"] == "qdrant") & (hard["ef"] == 64)].iloc[0]
    iterative = hard[(hard["engine"] == "pgvector") & (hard["iterative"] == "relaxed_order")]
    exact = pd.DataFrame([json.loads(l) for l in BENCH_EXACT_FILTERED.read_text().splitlines() if l.strip()])
    exact = exact[(exact["dataset"] == "synth-500000") & (exact["filter"] == "1pct") & (exact["ef"] == 64)]
    plain("cRecallQdrant", qdrant["recall"], 3, "recall de Qdrant, 500.000 vectores, filtro del 1 %")
    defs.append(("cMsQdrant", num(qdrant["p50_ms"], 2), "p50 de Qdrant (ms), mismo escenario"))
    defs.append(("cMsQdrantEn", f"\\mbox{{{num(qdrant['p50_ms'], 1).replace('{,}', '.')}}}", "p50 de Qdrant (ms), una cifra decimal, inglés"))
    defs.append(("cMsQdrantUno", num(qdrant["p50_ms"], 1), "p50 de Qdrant (ms), una cifra decimal"))
    plain("cRecallPgIterativo", iterative.loc[iterative["ef"] == 64, "recall"].iloc[0], 3,
          "recall de pgvector con barrido iterativo, ef_search = 64")
    plain("cRecallPgIterativoMax", iterative["recall"].max(), 3, "máximo recall de pgvector con barrido iterativo")
    defs.append(("cMsPgExacto", num(exact["p50_ms"].median(), 0), "p50 de la búsqueda exacta forzada (ms)"))
    plain("cRecallPgExacto", exact["recall"].median(), 1, "recall de la búsqueda exacta forzada, una cifra decimal",
          None)
    defs.append(("cRecallPgExactoEn", f"\\mbox{{{num(exact['recall'].median(), 1).replace('{,}', '.')}}}",
                 "recall de la búsqueda exacta forzada, inglés"))

    names = [n for n, _, _ in defs]
    duplicates = {n for n in names if names.count(n) > 1}
    bad = [n for n in names if not re.fullmatch(r"c[A-Za-z]+", n)]
    if duplicates or bad:
        raise ValueError(f"macro names: duplicated {duplicates}, invalid {bad}")
    lines = ["% Generado por evaluation/analysis/tables.py (cifras); no editar a mano.",
             "% Cifras clave de la prosa, con la misma fuente que las tablas de Resultados.", ""]
    lines += [f"\\newcommand{{\\{n}}}{{{v}}} % {c}" for n, v, c in defs]
    return "\n".join(lines) + "\n"


TABLES = {
    "res-kappa-cal": kappa_calibration,
    "res-kappa-val": kappa_validation,
    "res-pe1-global": pe1_global,
    "res-escalera": ladder,
    "res-pe1-categoria": by_category,
    "res-restricciones": compliance,
    "res-pe1-idioma": by_language,
    "res-posthoc": post_hoc,
    "res-agregacion": aggregation,
    "res-pe2": ragas,
    "res-pe2-iteraciones": ragas_iterations,
    "res-pe3-local": latency_local,
    "res-pe3-generacion": latency_generation,
    "res-ann-real": ann_real,
    "res-bench-sint": bench_synthetic,
    "res-kappa-jueces": kappa_judges,
    "res-robustez": robustness,
    "res-factorial": factorial,
    "res-factorial-celdas": factorial_cells,
    "res-bm25-rejilla": bm25_grid,
    "res-iteracion1": iteration1,
    "res-verificacion-humana": human_check,
    "res-carga": load_test,
    "res-pe2-contexto": context_metrics,
    "res-pe2-peldanos": rungs,
    "res-costo": cost,
}


# ---------------------------------------------------------------- regression check

NUMBER = re.compile(r"\d+(?:[.,]\d+)*")


def numbers(tex: str) -> list[str]:
    tex = tex.replace("{,}", ",").replace("\\,", " ")
    return NUMBER.findall(tex)


def chapter_table(chapter: str, label: str) -> str | None:
    match = re.search(r"\\begin\{table\}(?:(?!\\end\{table\}).)*?\\label\{" + re.escape(label) + r"\}.*?\\end\{table\}",
                      chapter, re.S)
    return match.group(0) if match else None


def check(generated: dict[str, str], chapter_path: Path) -> bool:
    chapter = chapter_path.read_text(encoding="utf-8")
    ok = True
    for name, tex in generated.items():
        old = chapter_table(chapter, f"tab:{name}")
        if old is None:
            print(f"{name}: no table with that label in {chapter_path} (already \\input?)")
            ok = False
            continue
        new_numbers, old_numbers = numbers(tex), numbers(old)
        if new_numbers == old_numbers:
            print(f"{name}: OK ({len(new_numbers)} numbers)")
            continue
        ok = False
        print(f"{name}: DIFFERENT")
        for i, (a, b) in enumerate(zip(old_numbers, new_numbers)):
            if a != b:
                print(f"    #{i}: chapter {a}  generated {b}")
        if len(new_numbers) != len(old_numbers):
            print(f"    lengths: chapter {len(old_numbers)}, generated {len(new_numbers)}")
    return ok


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", type=Path, default=Path("Tesis/Desarollo/borradores/tablas"))
    parser.add_argument("--check", type=Path, help="chapter with hand-written tables to compare against")
    args = parser.parse_args()
    generated = {name: build() for name, build in TABLES.items()}
    # A table whose data is not there yet (the RAGAS scores of the generation rungs) is skipped.
    for name in [n for n, tex in generated.items() if tex is None]:
        print(f"{name}: skipped, its data is missing", file=sys.stderr)
        del generated[name]
    if args.check:
        sys.exit(0 if check(generated, args.check) else 1)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, tex in generated.items():
        path = args.out / f"{name}.tex"
        path.write_text(tex, encoding="utf-8")
        print(path)
    path = args.out / "cifras.tex"
    path.write_text(cifras(), encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
