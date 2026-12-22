"""
INF 528 - Final Project: High-Resolution (300 DPI) Figure Generator
Reads live JSON results from outputs/ and generates:
  1. report/fig1_kg_architecture.png     (3-Layer Scaled KG: LPG + 3-Level RDFS/Chained Inference + Wikidata)
  2. report/fig2_indexing_benchmark.png  (Before vs. After Range Indexing PROFILE DB Hits)
  3. report/fig3_graphrag_3provenance.png (Extended GraphRAG Pipeline with 3-Way Provenance)
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT_DIR = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT_DIR / "outputs"
REP_DIR = ROOT_DIR / "report"

NAVY = "#0F172A"
SLATE = "#334155"
MUTED = "#64748B"
BLUE = "#1D4ED8"
BLUE_SOFT = "#EFF6FF"
BLUE_BORDER = "#93C5FD"
EMERALD = "#059669"
EMERALD_SOFT = "#ECFDF5"
EMERALD_BORDER = "#6EE7B7"
PURPLE = "#7C3AED"
PURPLE_SOFT = "#F5F3FF"
PURPLE_BORDER = "#C4B5FD"
AMBER = "#D97706"
AMBER_SOFT = "#FFFBEB"
AMBER_BORDER = "#FCD34D"
RED = "#DC2626"
RED_SOFT = "#FEF2F2"
RED_BORDER = "#FCA5A5"
BORDER = "#CBD5E1"
BG = "#F8FAFC"


def draw_box(ax, x, y, w, h, title, lines, fc, ec, title_col, title_fs=10.2, body_fs=8.4):
    box = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.0,rounding_size=0.025",
        facecolor=fc, edgecolor=ec, linewidth=1.6, zorder=3,
    )
    ax.add_patch(box)
    ax.text(x + w / 2, y + h - 0.035, title, ha="center", va="top",
            fontsize=title_fs, fontweight="bold", color=title_col, zorder=4)
    body = "\n".join(lines)
    ax.text(x + w / 2, y + h - 0.105, body, ha="center", va="top",
            fontsize=body_fs, color=NAVY, linespacing=1.45, zorder=4)


def make_fig1_kg_architecture(kg: dict) -> None:
    fk = kg["final_kg"]
    s1 = kg["stage1_lpg"]
    inf_map = {r["rel_type"]: r["cnt"] for r in kg["inferred_breakdown"]}

    fig, ax = plt.subplots(figsize=(11.2, 5.4), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5, 0.965,
        "Three-Layer Solar System Knowledge Graph Architecture (Final Project)",
        ha="center", va="top", fontsize=13.5, fontweight="bold", color=NAVY,
    )
    ax.text(
        0.5, 0.915,
        f"Total Graph: {fk['total_nodes']} Nodes · {fk['total_relationships']} Relationships · "
        f"{kg['validation_total_checked']} Domain Edges Validated ({kg['validation_total_violations']} RDFS Violations)",
        ha="center", va="top", fontsize=9.8, color=SLATE,
    )

    # Top Layer: 3-Level RDFS Ontology
    top_box = FancyBboxPatch(
        (0.03, 0.61), 0.94, 0.255,
        boxstyle="round,pad=0.0,rounding_size=0.022",
        facecolor="#F1F5F9", edgecolor=NAVY, linewidth=1.4, linestyle="--", zorder=1,
    )
    ax.add_patch(top_box)
    ax.text(
        0.048, 0.850,
        f"RDFS ONTOLOGY LAYER  ({fk['rdfs_classes']} rdfs:Class · {fk['rdfs_properties']} rdf:Property · 85 Triples loaded via rdflib-neo4j)",
        ha="left", va="top", fontsize=9.2, fontweight="bold", color=NAVY, zorder=2,
    )

    # Class nodes (3 hierarchy levels)
    def cls_pill(cx, cy, w, h, lbl, fc=NAVY, tc="white"):
        p = FancyBboxPatch(
            (cx - w / 2, cy - h / 2), w, h,
            boxstyle="round,pad=0.0,rounding_size=0.015",
            facecolor=fc, edgecolor=NAVY, linewidth=1.0, zorder=4,
        )
        ax.add_patch(p)
        ax.text(cx, cy, lbl, ha="center", va="center", fontsize=8.2, fontweight="bold", color=tc, zorder=5)

    # Level 0
    cls_pill(0.29, 0.79, 0.145, 0.044, "CelestialBody", fc=NAVY)
    cls_pill(0.545, 0.79, 0.105, 0.044, "Region", fc=SLATE)
    cls_pill(0.685, 0.79, 0.130, 0.044, "SpaceMission", fc=SLATE)
    cls_pill(0.865, 0.79, 0.105, 0.044, "Agent", fc=PURPLE)

    # Level 1
    cls_pill(0.115, 0.715, 0.085, 0.040, "Star", fc=BLUE)
    cls_pill(0.29, 0.715, 0.135, 0.040, "PlanetaryBody", fc=BLUE)
    cls_pill(0.45, 0.715, 0.095, 0.040, "Moon", fc=BLUE)
    cls_pill(0.795, 0.715, 0.115, 0.040, "Astronomer", fc=PURPLE)
    cls_pill(0.915, 0.715, 0.105, 0.040, "SpaceAgency", fc=PURPLE)

    # Level 2
    cls_pill(0.225, 0.642, 0.095, 0.038, "Planet", fc="#2563EB")
    cls_pill(0.365, 0.642, 0.115, 0.038, "DwarfPlanet", fc="#2563EB")

    # subClassOf arrows
    sub_edges = [
        ((0.115, 0.736), (0.245, 0.768)),
        ((0.29, 0.736), (0.29, 0.768)),
        ((0.45, 0.736), (0.335, 0.768)),
        ((0.225, 0.662), (0.27, 0.694)),
        ((0.365, 0.662), (0.31, 0.694)),
        ((0.795, 0.736), (0.85, 0.768)),
        ((0.915, 0.736), (0.88, 0.768)),
    ]
    for p1, p2 in sub_edges:
        ax.annotate("", xy=p2, xytext=p1,
                    arrowprops=dict(arrowstyle="->", color=SLATE, lw=1.0), zorder=3)
    ax.text(0.050, 0.644, "3-Level\nrdfs:subClassOf", ha="left", va="center", fontsize=7.6, style="italic", color=MUTED)

    # Bottom 3 Provenance Pillars (clean gaps, zero overlap)
    draw_box(
        ax, 0.03, 0.125, 0.296, 0.415,
        "Layer 1 · Explicit Hand-Built LPG",
        [
            f"• {s1['nodes']} Domain Nodes (36/36 Wikipedia)",
            "  1 Star · 8 Planets · 2 DwarfPlanets",
            "  12 Moons · 4 Regions · 9 Missions",
            f"• {fk['explicit_rels']} Explicit Relationships:",
            "  ORBITS (22), LOCATED_IN (10),",
            "  EXPLORED (24), NEXT_REGION (3)",
            "• Provenance: explicit",
        ],
        fc=BLUE_SOFT, ec=BLUE, title_col=BLUE, title_fs=9.8, body_fs=8.2,
    )

    draw_box(
        ax, 0.352, 0.125, 0.296, 0.415,
        "Layer 2 · Chained Cypher Inference",
        [
            f"• {fk['inferred_rels']} Materialized Edges (inferred: true)",
            f"• Rule 1 · ORBITS_SUN_INDIRECTLY ({inf_map.get('ORBITS_SUN_INDIRECTLY', 0)})",
            "  Moon → Planet/DwarfPlanet → Sun",
            f"• Rule 2 · INDIRECTLY_LOCATED_IN ({inf_map.get('INDIRECTLY_LOCATED_IN', 0)})",
            "  Moon → Host → Region",
            f"• Rule 3 (Chained) · EXPLORED_REGION ({inf_map.get('EXPLORED_REGION', 0)})",
            "  Mission → Body → (Inferred) Region",
        ],
        fc=EMERALD_SOFT, ec=EMERALD, title_col=EMERALD, title_fs=9.8, body_fs=8.2,
    )

    draw_box(
        ax, 0.674, 0.125, 0.296, 0.415,
        "Layer 3 · External Wikidata KB",
        [
            f"• {fk['wikidata_enriched_nodes']} Linked Nodes (verified QIDs)",
            "• Live SPARQL scalar enrichment:",
            "  gravity, eccentricity, SI density,",
            "  COSPAR ID, launch date & site",
            f"• +{fk['wikidata_new_nodes']} New Nodes (Astronomer/Agency)",
            f"• +{fk['wikidata_rels']} Edges (DISCOVERED_BY,",
            "  OPERATED_BY · source: 'wikidata')",
        ],
        fc=PURPLE_SOFT, ec=PURPLE, title_col=PURPLE, title_fs=9.8, body_fs=8.2,
    )

    # Arrows connecting layers & INSTANCE_OF upward
    for cx, col in [(0.178, BLUE), (0.50, EMERALD), (0.822, PURPLE)]:
        ax.annotate("", xy=(cx, 0.608), xytext=(cx, 0.543),
                    arrowprops=dict(arrowstyle="->", color=col, lw=1.3, ls=":"), zorder=4)
    ax.text(0.50, 0.576, f"{fk['instance_of_rels']} :INSTANCE_OF links  (0 unlinked nodes)",
            ha="center", va="center", fontsize=8.1, fontweight="bold", color=SLATE,
            bbox=dict(boxstyle="round,pad=0.22", facecolor="white", edgecolor=BORDER, lw=0.8))

    # Footer bar: Range Indexing layer
    idx_bar = FancyBboxPatch(
        (0.03, 0.025), 0.94, 0.064,
        boxstyle="round,pad=0.0,rounding_size=0.018",
        facecolor=AMBER_SOFT, edgecolor=AMBER, linewidth=1.3, zorder=3,
    )
    ax.add_patch(idx_bar)
    ax.text(
        0.50, 0.057,
        "Performance Layer: 14 Neo4j RANGE Indexes on Frequently Queried Properties  (NodeByLabelScan → NodeIndexSeek / NodeIndexSeekByRange)",
        ha="center", va="center", fontsize=8.0, fontweight="bold", color=AMBER, zorder=4,
    )

    plt.tight_layout(pad=0.2)
    REP_DIR.mkdir(parents=True, exist_ok=True)
    out = REP_DIR / "fig1_kg_architecture.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {out}")


def make_fig2_indexing_benchmark(bench: dict) -> None:
    comps = bench["comparisons"]
    short_labels = {
        "Q1": "Q1\nMoon Lookup\n(Inferred)",
        "Q2": "Q2\nDiscovery Year\nRange + Wikidata",
        "Q3": "Q3\nPlanet Type\nFilter",
        "Q4": "Q4\nMission Lookup\n(Chained Rule)",
        "Q5": "Q5\n5-Hop Shortest\nPath",
        "Q6": "Q6\nWikidata\nAstronomer",
    }
    labels = [short_labels.get(c["id"], c["id"]) for c in comps]
    before_hits = [c["before_db_hits"] for c in comps]
    after_hits = [c["after_db_hits"] for c in comps]
    pcts = [c["db_hits_reduction_pct"] for c in comps]

    x = list(range(len(comps)))
    width = 0.36

    fig, ax = plt.subplots(figsize=(10.6, 4.7), dpi=300)
    bars_b = ax.bar([i - width / 2 for i in x], before_hits, width,
                    label="Before Indexing (NodeByLabelScan)", color="#EF4444", edgecolor="#B91C1C", linewidth=0.8, zorder=3)
    bars_a = ax.bar([i + width / 2 for i in x], after_hits, width,
                    label="After Range Indexing (NodeIndexSeek)", color="#10B981", edgecolor="#047857", linewidth=0.8, zorder=3)

    ax.set_ylabel("Neo4j PROFILE DB Hits (Lower is Better)", fontsize=10.5, fontweight="bold", color=NAVY)
    ax.set_title(
        f"Neo4j Range Indexing Performance: PROFILE DB Hits Before vs. After Indexing\n"
        f"Total DB Hits Reduced from {bench['total_db_hits_before']} → {bench['total_db_hits_after']} "
        f"(-{bench['overall_db_hits_reduction_pct']}% across {len(comps)} Benchmark Queries)",
        fontsize=11.5, fontweight="bold", color=NAVY, pad=14,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=8.7, color=NAVY)
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color=BORDER, zorder=0)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(BORDER)
    ax.spines["bottom"].set_color(BORDER)

    max_h = max(before_hits) if before_hits else 100
    ax.set_ylim(0, max_h * 1.24)

    for b, a, pct in zip(bars_b, bars_a, pcts):
        bh = b.get_height()
        ah = a.get_height()
        ax.text(b.get_x() + b.get_width() / 2, bh + max_h * 0.015, f"{int(bh)}",
                ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#B91C1C")
        ax.text(a.get_x() + a.get_width() / 2, ah + max_h * 0.015, f"{int(ah)}",
                ha="center", va="bottom", fontsize=8.4, fontweight="bold", color="#047857")
        mid_x = (b.get_x() + b.get_width() / 2 + a.get_x() + a.get_width() / 2) / 2
        top_y = max(bh, ah) + max_h * 0.085
        ax.text(mid_x, top_y, f"-{pct:.1f}%", ha="center", va="bottom", fontsize=8.2, fontweight="bold",
                color=BLUE, bbox=dict(boxstyle="round,pad=0.18", facecolor=BLUE_SOFT, edgecolor=BLUE_BORDER, lw=0.7))

    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor=BORDER, fontsize=9.0)
    plt.tight_layout()
    out = REP_DIR / "fig2_indexing_benchmark.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {out}")


def make_fig3_graphrag_3provenance() -> None:
    fig, ax = plt.subplots(figsize=(11.2, 3.6), dpi=300)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(
        0.5, 0.94,
        "Extended Solar System GraphRAG (Text2Cypher) Pipeline with 3-Way Provenance",
        ha="center", va="top", fontsize=12.5, fontweight="bold", color=NAVY,
    )

    stages = [
        (0.020, "1. User Query", ["5 Question Types", "incl. 4–5 Hop Paths", "& Wikidata Queries"], BLUE_SOFT, BLUE, BLUE),
        (0.218, "2. LLM Text2Cypher", ["Gemini 3.5 Flash-Lite", "Full 3-Layer Schema", "(temp = 0.0)"], PURPLE_SOFT, PURPLE, PURPLE),
        (0.416, "3. Safety & Repair", ["Read-Only Guard", "+ Neo4j Syntax Error", "Auto-Retry Loop"], AMBER_SOFT, AMBER, AMBER),
        (0.614, "4. Indexed Neo4j KG", ["14 Range Indexes", "LPG + Chained Rules", "+ Wikidata Layer"], EMERALD_SOFT, EMERALD, EMERALD),
        (0.812, "5. Grounded Answer", ["Gemini 3.5 Flash-Lite", "Strict JSON Grounding", "+ 3-Way Provenance"], RED_SOFT, RED, RED),
    ]
    w, h, y = 0.168, 0.47, 0.25

    for x, title, lines, fc, ec, tc in stages:
        box = FancyBboxPatch(
            (x, y), w, h,
            boxstyle="round,pad=0.0,rounding_size=0.025",
            facecolor=fc, edgecolor=ec, linewidth=1.6, zorder=3,
        )
        ax.add_patch(box)
        ax.text(x + w / 2, y + h - 0.055, title, ha="center", va="top",
                fontsize=9.3, fontweight="bold", color=tc, zorder=4)
        ax.text(x + w / 2, y + h - 0.175, "\n".join(lines), ha="center", va="top",
                fontsize=8.2, color=NAVY, linespacing=1.42, zorder=4)

    for i in range(len(stages) - 1):
        x1 = stages[i][0] + w + 0.004
        x2 = stages[i + 1][0] - 0.004
        ax.annotate("", xy=(x2, y + h / 2), xytext=(x1, y + h / 2),
                    arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.6), zorder=4)

    # Auto-repair curved red dashed arrow from stage 3 back to stage 2
    arc = FancyArrowPatch(
        (0.500, y - 0.012), (0.302, y - 0.012),
        connectionstyle="arc3,rad=-0.28",
        arrowstyle="-|>", mutation_scale=12,
        linestyle="--", linewidth=1.4, color=RED, zorder=4,
    )
    ax.add_patch(arc)
    ax.text(0.401, 0.08, "On Neo4j syntax error: feed exact error back to LLM for auto-repair",
            ha="center", va="center", fontsize=8.0, style="italic", color=RED)

    # 3-Way Provenance Audit pill cleanly framing Stages 4 & 5
    prov_box = FancyBboxPatch(
        (0.430, 0.775), 0.550, 0.092,
        boxstyle="round,pad=0.0,rounding_size=0.02",
        facecolor=EMERALD_SOFT, edgecolor=EMERALD, linewidth=1.2, zorder=3,
    )
    ax.add_patch(prov_box)
    ax.text(
        0.705, 0.821,
        "Deterministic 3-Way Provenance Classifier:  explicit  |  inferred: true  |  source: 'wikidata'",
        ha="center", va="center", fontsize=8.1, fontweight="bold", color=EMERALD, zorder=4,
    )

    plt.tight_layout(pad=0.2)
    out = REP_DIR / "fig3_graphrag_3provenance.png"
    fig.savefig(out, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved {out}")


def main() -> None:
    kg = json.loads((OUT_DIR / "kg_pipeline_summary.json").read_text(encoding="utf-8"))
    bench = json.loads((OUT_DIR / "indexing_benchmark.json").read_text(encoding="utf-8"))
    make_fig1_kg_architecture(kg)
    make_fig2_indexing_benchmark(bench)
    make_fig3_graphrag_3provenance()


if __name__ == "__main__":
    main()
