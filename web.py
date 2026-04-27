from __future__ import annotations

from pathlib import Path
from tempfile import mkdtemp
from typing import Any

import gradio as gr

from .core import EvaluationResult, evaluate_video, render_timeline_plot


def analyze_video_file(
    video_path: str | Path,
    output_dir: str | Path | None = None,
    checkpoint_path: str | Path | None = None,
) -> tuple[str, str, dict[str, Any]]:
    result = evaluate_video(video_path, checkpoint_path=checkpoint_path)
    plot_dir = Path(output_dir) if output_dir is not None else Path(mkdtemp(prefix="physlint-web-"))
    plot_path = render_timeline_plot(result, plot_dir / "timeline.png")
    return _format_summary(result), str(plot_path), result.to_dict()


def build_demo(checkpoint_path: str | Path | None = None) -> gr.Blocks:
    with gr.Blocks() as demo:
        gr.Markdown(
            "# PhysLint\n"
            "Upload a generated video, inspect the physics plausibility score, and visualize the latent error curve."
        )
        with gr.Row():
            video_input = gr.File(label="Video", file_types=[".mp4", ".mov", ".mkv", ".webm"], type="filepath")
            with gr.Column():
                gr.Markdown("## Summary")
                summary_output = gr.Markdown()
                plot_output = gr.Image(label="Timeline Plot", type="filepath")
        details_output = gr.JSON(label="Structured Result")
        analyze_button = gr.Button("Analyze video", variant="primary")

        analyze_button.click(
            fn=lambda file_path: _analyze_for_ui(file_path, checkpoint_path=checkpoint_path),
            inputs=[video_input],
            outputs=[summary_output, plot_output, details_output],
        )

    return demo


def launch_ui(*, host: str = "127.0.0.1", port: int = 7860, share: bool = False, checkpoint_path: str | Path | None = None) -> None:
    demo = build_demo(checkpoint_path=checkpoint_path)
    demo.launch(server_name=host, server_port=port, share=share, theme=gr.themes.Ocean(), title="PhysLint")


def _analyze_for_ui(file_path: str | None, *, checkpoint_path: str | Path | None = None) -> tuple[str, str, dict[str, Any]]:
    if not file_path:
        raise gr.Error("Upload a video file before running PhysLint.")
    return analyze_video_file(file_path, checkpoint_path=checkpoint_path)


def _format_summary(result: EvaluationResult) -> str:
    lines = [f"**Physics Score:** {result.score}/100"]
    if result.has_anomaly:
        start = f"{result.anomaly_start_seconds:.0f}s"
        end = f"{result.anomaly_end_seconds:.0f}s"
        lines.append(f"**Physics anomaly:** detected between {start} and {end}.")
    else:
        lines.append("**Physics anomaly:** none detected.")
    if result.peak_error_point is not None:
        lines.append(f"**Peak latent error:** {result.peak_error_point.error:.3f} at t={result.peak_error_point.second}s.")
    lines.extend(f"- {note}" for note in result.notes)
    return "\n".join(lines)