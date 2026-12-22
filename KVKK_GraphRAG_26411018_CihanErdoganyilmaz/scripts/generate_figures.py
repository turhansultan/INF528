#!/usr/bin/env python3
"""
INF 528 - Final Project: Generate Publication-Quality High-DPI Figures for Report & Slides
Reads live results from:
  - performance/indexing_results.json
  - performance/pruning_results.json
  - chatbot/evaluation_results.json
  - wikidata/wikidata_enrichment.json
Outputs 4 crisp 300-DPI PNG figures into report/figures/.
"""

from __future__ import annotations

import json
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", "/tmp/matplotlib_kvkk_final")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FIG_DIR = PROJECT_ROOT / "report" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#0F172A"
BLUE = "#1D4ED8"
TEAL = "#0D9488"
AMBER = "#D97706"
PURPLE = "#7C3AED"
RED = "#DC2626"
SLATE = "#475569"
LIGHT_GRID = "#E2E8F0"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
    "grid.color": LIGHT_GRID,
    "grid.linestyle": "--",
    "grid.alpha": 0.7,
})


def fig1_scaling_and_provenance(wd_data: dict) -> None:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.2), gridspec_kw={"width_ratios": [1.45, 1.0]})
    fig.patch.set_facecolor("white")

    metrics = [
        "Domain\nNodes",
        "Explicit\nEdges",
        "Inferred\nEdges",
        "RDFS\nClasses",
        "Wikidata\nQIDs",
        "Range\nIndexes",
    ]
    a4_vals = [62, 107, 43, 31, 0, 0]
    fp_vals = [105, 216, 145, 40, 15, 22]

    x = np.arange(len(metrics))
    w = 0.36
    b1 = ax1.bar(x - w / 2, a4_vals, width=w, label="Assignment #4 (Prototype)", color="#94A3B8", edgecolor="white")
    b2 = ax1.bar(x + w / 2, fp_vals, width=w, label="Final Project (Full-Scale)", color=BLUE, edgecolor="white")

    ax1.set_xticks(x)
    ax1.set_xticklabels(metrics, fontsize=9, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Count", fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.set_title("A. Scaling Transformation: Assignment #4 → Final Project", fontsize=10.5, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="y", zorder=0)
    ax1.set_axisbelow(True)
    ax1.set_ylim(0, max(fp_vals) * 1.18)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.5, loc="upper right")
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    for bars, col in [(b1, SLATE), (b2, NAVY)]:
        for bar in bars:
            h = bar.get_height()
            ax1.text(bar.get_x() + bar.get_width() / 2, h + 3, f"{int(h)}", ha="center", va="bottom", fontsize=8, fontweight="bold", color=col)

    # Right panel: 3-tier provenance breakdown of non-ontology domain/external edges
    prov_map = {row["provenance"]: row["edges"] for row in wd_data["provenance_counts"]}
    sizes = [prov_map.get("explicit", 216), prov_map.get("inferred", 145), prov_map.get("wikidata", 19)]
    labels = [
        f"Explicit\n(Hand-Built)\n{sizes[0]} edges",
        f"Inferred\n(inferred: true)\n{sizes[1]} edges",
        f"Wikidata\n(source: \"wikidata\")\n{sizes[2]} edges",
    ]
    colors = [BLUE, TEAL, AMBER]
    wedges, texts, autotexts = ax2.pie(
        sizes,
        labels=labels,
        colors=colors,
        autopct="%1.1f%%",
        startangle=135,
        pctdistance=0.72,
        wedgeprops={"width": 0.48, "edgecolor": "white", "linewidth": 2},
        textprops={"fontsize": 8.2, "color": NAVY, "fontweight": "bold"},
    )
    for at in autotexts:
        at.set_color("white")
        at.set_fontsize(8)
        at.set_fontweight("bold")
    total_edges = sum(sizes)
    ax2.text(0, 0, f"{total_edges}\nDomain &\nKB Edges", ha="center", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.set_title("B. 3-Way Provenance Edge Distribution", fontsize=10.5, fontweight="bold", color=NAVY, pad=10)

    plt.tight_layout(pad=1.6)
    out = FIG_DIR / "fig1_scaling_architecture.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Saved {out}")


def fig2_indexing_performance(idx_data: dict) -> None:
    queries = idx_data["queries"]
    short_names = {
        "IQ1": "IQ1: Article ID Point Lookup",
        "IQ2": "IQ2: Article Name + Obligation",
        "IQ3": "IQ3: Article Range (10..18)",
        "IQ4": "IQ4: Activity Audit by ID",
        "IQ5": "IQ5: Activity Filter by Sector",
        "IQ6": "IQ6: RDFS subClassOf* Lookup",
        "IQ7": "IQ7: 5-Hop Grounding Path",
        "IQ8": "IQ8: Wikidata Lookup by QID",
    }
    q_labels = [short_names.get(q["id"], f"{q['id']}: {q['name']}") for q in queries]
    before = [q["before_db_hits"] for q in queries]
    after = [q["after_db_hits"] for q in queries]
    savings = [q["db_hits_reduction_pct"] for q in queries]

    fig, ax = plt.subplots(figsize=(10.5, 4.6))
    fig.patch.set_facecolor("white")

    y = np.arange(len(q_labels))
    h = 0.36
    ax.barh(y - h / 2, before, height=h, label="Before Indexing (Scan)", color="#F87171", edgecolor="white")
    ax.barh(y + h / 2, after, height=h, label="After 22 Range Indexes (NodeIndexSeek)", color=TEAL, edgecolor="white")

    ax.set_yticks(y)
    ax.set_yticklabels(q_labels, fontsize=8.5, fontweight="bold", color=NAVY)
    ax.invert_yaxis()
    ax.set_xlabel("Neo4j PROFILE Total DB Hits (Lower is Better)", fontsize=9.5, fontweight="bold", color=NAVY)
    s = idx_data["summary"]
    ax.set_title(
        f"Neo4j Range Indexing Impact: Total DB Hits {s['total_db_hits_before']} → {s['total_db_hits_after']} "
        f"(-{s['overall_db_hits_reduction_pct']:.1f}%) | Warm Latency -{s['overall_median_latency_reduction_pct']:.1f}%",
        fontsize=10.2,
        fontweight="bold",
        color=NAVY,
        pad=10,
    )
    ax.grid(axis="x", zorder=0)
    ax.set_axisbelow(True)
    ax.set_xlim(0, max(before) * 1.24)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.5, loc="lower right")

    for i, (b, a, pct) in enumerate(zip(before, after, savings)):
        ax.text(b + 2.5, i - h / 2, f"{b}", va="center", fontsize=8, color="#991B1B", fontweight="bold")
        ax.text(a + 2.5, i + h / 2, f"{a} (-{pct:.1f}%)", va="center", fontsize=8, color="#0F766E", fontweight="bold")

    plt.tight_layout()
    out = FIG_DIR / "fig2_indexing_performance.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Saved {out}")


def fig3_schema_pruning(prune_data: dict) -> None:
    rows = prune_data["per_question"]
    s = prune_data["summary"]
    qids = [r["id"] for r in rows]
    f_tok = [r["full_t2c_prompt_tokens"] for r in rows]
    p_tok = [r["pruned_t2c_prompt_tokens"] for r in rows]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.3), gridspec_kw={"width_ratios": [1.85, 1.0]})
    fig.patch.set_facecolor("white")

    x = np.arange(len(qids))
    w = 0.38
    ax1.bar(x - w / 2, f_tok, width=w, label=f"Full Schema (avg {s['full_avg_t2c_prompt_tokens']:.0f} tok)", color="#94A3B8", edgecolor="white")
    ax1.bar(x + w / 2, p_tok, width=w, label=f"Pruned Schema (avg {s['pruned_avg_t2c_prompt_tokens']:.0f} tok, -{s['t2c_prompt_token_reduction_pct']:.1f}%)", color=PURPLE, edgecolor="white")

    ax1.set_xticks(x)
    ax1.set_xticklabels(qids, fontsize=8.5, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Text2Cypher Prompt Tokens", fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.set_title("A. Per-Question Prompt Token Cost (Full vs. Pruned Schema)", fontsize=10.2, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="y", zorder=0)
    ax1.set_axisbelow(True)
    ax1.set_ylim(0, max(f_tok) * 1.22)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.3, loc="upper right")

    # Right panel: Latency & Accuracy summary comparison
    cats = ["Text2Cypher\nLatency (s)", "End-to-End\nLatency (s)"]
    full_lat = [s["full_mean_cypher_ms"] / 1000.0, s["full_mean_total_ms"] / 1000.0]
    pruned_lat = [s["pruned_mean_cypher_ms"] / 1000.0, s["pruned_mean_total_ms"] / 1000.0]

    x2 = np.arange(len(cats))
    b1 = ax2.bar(x2 - 0.18, full_lat, width=0.34, label=f"Full ({s['full_accuracy_pct']:.1f}% acc)", color="#94A3B8", edgecolor="white")
    b2 = ax2.bar(x2 + 0.18, pruned_lat, width=0.34, label=f"Pruned ({s['pruned_accuracy_pct']:.1f}% acc)", color=PURPLE, edgecolor="white")
    ax2.set_xticks(x2)
    ax2.set_xticklabels(cats, fontsize=9, fontweight="bold", color=NAVY)
    ax2.set_ylabel("Mean Response Time (seconds)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.set_title("B. Mean Latency & Accuracy Trade-off", fontsize=10.2, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="y", zorder=0)
    ax2.set_axisbelow(True)
    ax2.set_ylim(0, max(full_lat + pruned_lat) * 1.28)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.3, loc="upper left")

    for bars in (b1, b2):
        for bar in bars:
            h = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width() / 2, h + 0.15, f"{h:.2f}s", ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=NAVY)

    plt.tight_layout(pad=1.5)
    out = FIG_DIR / "fig3_schema_pruning.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Saved {out}")


def fig4_eval_and_chain(eval_data: dict) -> None:
    by_type = eval_data["summary"]["by_question_type"]
    qtypes = ["Entity information", "Relationship", "Path-finding", "Listing", "Comparison"]
    short_labels = ["Entity Info\n(incl. Wikidata)", "Relationship\n(Chained+WD)", "Path-Finding\n(4–5 Hops)", "Listing\n(RDFS+Trans.)", "Comparison\n(8 Act.+GDPR)"]
    full_acc = [by_type[t]["full_correct"] / by_type[t]["total"] * 100.0 for t in qtypes]
    pruned_acc = [by_type[t]["pruned_correct"] / by_type[t]["total"] * 100.0 for t in qtypes]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.2), gridspec_kw={"width_ratios": [1.3, 1.0]})
    fig.patch.set_facecolor("white")

    x = np.arange(len(qtypes))
    w = 0.35
    b1 = ax1.bar(x - w / 2, full_acc, width=w, label="Full Schema", color="#64748B", edgecolor="white")
    b2 = ax1.bar(x + w / 2, pruned_acc, width=w, label="Pruned Schema (Production)", color=TEAL, edgecolor="white")

    ax1.set_xticks(x)
    ax1.set_xticklabels(short_labels, fontsize=8.2, fontweight="bold", color=NAVY)
    ax1.set_ylabel("Accuracy (%)", fontsize=9.5, fontweight="bold", color=NAVY)
    ax1.set_ylim(0, 120)
    ax1.set_title("A. 15-Question Gold-Standard Accuracy by Question Type", fontsize=10.2, fontweight="bold", color=NAVY, pad=10)
    ax1.grid(axis="y", zorder=0)
    ax1.set_axisbelow(True)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.legend(frameon=True, facecolor="white", edgecolor="#CBD5E1", fontsize=8.3, loc="lower right")

    for i, (fa, pa) in enumerate(zip(full_acc, pruned_acc)):
        ax1.text(i - w / 2, fa + 2.5, f"{fa:.0f}%", ha="center", va="bottom", fontsize=8, fontweight="bold", color=SLATE)
        ax1.text(i + w / 2, pa + 2.5, f"{pa:.0f}%", ha="center", va="bottom", fontsize=8, fontweight="bold", color="#0F766E")

    # Right panel: 3-Stage Chained Inference Breakdown (145 inferred:true edges)
    stages = [
        "Stage 1\nRDFS & Transitive\n(Rules 1,4,5,6)",
        "Stage 2\nChained on Stage 1\n(Rules 2,7)",
        "Stage 3\nChained on Stage 2\n(Rules 3,8)",
    ]
    stage_counts = [75, 48, 22]  # 45+1+19+10=75; 19+29=48; 5+17=22 -> total 145
    stage_colors = [BLUE, TEAL, AMBER]
    bars = ax2.bar(stages, stage_counts, width=0.68, color=stage_colors, edgecolor="white")
    ax2.set_ylabel("Generated inferred: true Edges", fontsize=9.5, fontweight="bold", color=NAVY)
    ax2.set_ylim(0, 96)
    ax2.set_title("B. 3-Stage Chained Inference Pipeline (145 Edges)", fontsize=10.2, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="y", zorder=0)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.tick_params(axis="x", labelsize=8.0)
    notes = [
        "MUST_COMPLY: 45\nIMPACTS: 19\nAUTH: 10 | JOINT: 1",
        "PRECEDENT: 29\nEXPOSED: 19",
        "ENFORCE: 17\nAGGRAV: 5",
    ]
    for bar, cnt, note in zip(bars, stage_counts, notes):
        ax2.text(bar.get_x() + bar.get_width() / 2, cnt + 2, f"{cnt} edges", ha="center", va="bottom", fontsize=9, fontweight="bold", color=NAVY)
        ax2.text(bar.get_x() + bar.get_width() / 2, cnt / 2, note, ha="center", va="center", fontsize=6.6, color="white", fontweight="bold")

    plt.tight_layout(pad=1.5)
    out = FIG_DIR / "fig4_eval_accuracy_chain.png"
    fig.savefig(out, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[OK] Saved {out}")


def main() -> None:
    wd_data = json.loads((PROJECT_ROOT / "wikidata" / "wikidata_enrichment.json").read_text(encoding="utf-8"))
    idx_data = json.loads((PROJECT_ROOT / "performance" / "indexing_results.json").read_text(encoding="utf-8"))
    prune_data = json.loads((PROJECT_ROOT / "performance" / "pruning_results.json").read_text(encoding="utf-8"))
    eval_data = json.loads((PROJECT_ROOT / "chatbot" / "evaluation_results.json").read_text(encoding="utf-8"))

    fig1_scaling_and_provenance(wd_data)
    fig2_indexing_performance(idx_data)
    fig3_schema_pruning(prune_data)
    fig4_eval_and_chain(eval_data)


if __name__ == "__main__":
    main()
