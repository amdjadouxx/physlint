#!/usr/bin/env python3
"""
Generate visual comparison report of benchmark results.
Usage:
  python scripts/generate_report.py                # Generate from benchmark.json
  python scripts/generate_report.py --retrain      # Auto-retrain if needed
"""

import json
import logging
from pathlib import Path

try:
    import matplotlib.pyplot as plt
    import numpy as np
except ImportError:
    print("matplotlib required: pip install matplotlib")
    raise SystemExit(1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def generate_comparison_report(
    benchmark_path: Path = Path("outputs/benchmark.json"),
    output_dir: Path = Path("outputs"),
) -> None:
    """Generate visual comparison of benchmark results."""
    if not benchmark_path.exists():
        logger.error(f"Benchmark file not found: {benchmark_path}")
        raise SystemExit(1)

    with open(benchmark_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    output_dir.mkdir(parents=True, exist_ok=True)

    # Extract data for plotting
    names = []
    avg_scores = []
    stdev_scores = []
    anomaly_counts = []
    colors = ["#3498db", "#2ecc71", "#e74c3c"]  # Blue, Green, Red

    for bench in data["benchmarks"]:
        names.append(bench["name"])
        metrics = bench["metrics"]
        avg_scores.append(metrics["avg_score"])
        stdev_scores.append(metrics["stdev_score"])
        anomaly_counts.append(metrics["num_anomalies_detected"])

    # Create figure with subplots
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    fig.suptitle("Model Benchmark Comparison", fontsize=16, fontweight="bold")

    # Plot 1: Average Score
    ax = axes[0]
    bars1 = ax.bar(names, avg_scores, color=colors, alpha=0.7, edgecolor="black")
    ax.set_ylabel("Average Score", fontsize=12)
    ax.set_title("Average Anomaly Score", fontsize=12)
    ax.set_ylim(0, 100)
    ax.grid(axis="y", alpha=0.3)
    for i, (bar, score) in enumerate(zip(bars1, avg_scores)):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 1, f"{score:.1f}", ha="center")

    # Plot 2: Score Stability (Stdev)
    ax = axes[1]
    bars2 = ax.bar(names, stdev_scores, color=colors, alpha=0.7, edgecolor="black")
    ax.set_ylabel("Stdev Score", fontsize=12)
    ax.set_title("Score Stability (Lower is Better)", fontsize=12)
    ax.grid(axis="y", alpha=0.3)
    for i, (bar, stdev) in enumerate(zip(bars2, stdev_scores)):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1, f"{stdev:.2f}", ha="center")

    # Plot 3: False Positives (Anomaly Count)
    ax = axes[2]
    bars3 = ax.bar(names, anomaly_counts, color=colors, alpha=0.7, edgecolor="black")
    ax.set_ylabel("Anomalies Detected", fontsize=12)
    ax.set_title(f"False Positives (out of {data['num_test']} test videos)", fontsize=12)
    ax.set_ylim(0, max(anomaly_counts) + 1 if anomaly_counts else 1)
    ax.grid(axis="y", alpha=0.3)
    for i, (bar, count) in enumerate(zip(bars3, anomaly_counts)):
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.05, f"{int(count)}", ha="center")

    plt.tight_layout()
    comparison_path = output_dir / "benchmark_comparison.png"
    plt.savefig(comparison_path, dpi=150, bbox_inches="tight")
    logger.info(f"✓ Comparison plot saved: {comparison_path}")
    plt.close()

    # Create detailed metrics table
    fig, ax = plt.subplots(figsize=(12, 4))
    ax.axis("tight")
    ax.axis("off")

    # Prepare table data
    table_data = [
        ["Model", "Avg Score", "Stdev", "Anomalies", "Min-Max", "Hyperparams"],
    ]

    for bench in data["benchmarks"]:
        name = bench["name"]
        metrics = bench["metrics"]
        hyperparams = (
            f"fs={metrics['frame_size']}, ld={metrics['latent_dim']}, cs={metrics['context_size']}"
        )
        table_data.append(
            [
                name,
                f"{metrics['avg_score']:.1f}",
                f"{metrics['stdev_score']:.2f}",
                f"{metrics['num_anomalies_detected']}/{data['num_test']}",
                f"{metrics['min_score']}-{metrics['max_score']}",
                hyperparams,
            ]
        )

    table = ax.table(cellText=table_data, cellLoc="center", loc="center", colWidths=[0.1, 0.12, 0.1, 0.15, 0.15, 0.38])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)

    # Style header row
    for i in range(6):
        table[(0, i)].set_facecolor("#34495e")
        table[(0, i)].set_text_props(weight="bold", color="white")

    # Alternate row colors
    for i in range(1, len(table_data)):
        for j in range(6):
            if i % 2 == 0:
                table[(i, j)].set_facecolor("#ecf0f1")
            else:
                table[(i, j)].set_facecolor("white")

    plt.title(
        f"Benchmark Metrics Summary\n({data['num_videos_downloaded']} videos, {data['num_train']} train, {data['num_test']} test)",
        fontweight="bold",
    )
    metrics_path = output_dir / "benchmark_metrics_table.png"
    plt.savefig(metrics_path, dpi=150, bbox_inches="tight")
    logger.info(f"✓ Metrics table saved: {metrics_path}")
    plt.close()

    # Print summary
    logger.info("\n" + "=" * 60)
    logger.info("BENCHMARK REPORT GENERATED")
    logger.info("=" * 60)
    logger.info(f"Comparison plot: outputs/benchmark_comparison.png")
    logger.info(f"Metrics table: outputs/benchmark_metrics_table.png")
    logger.info(f"JSON data: {benchmark_path}")


if __name__ == "__main__":
    generate_comparison_report()
