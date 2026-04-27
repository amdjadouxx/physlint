from __future__ import annotations

import argparse
import json
import logging
import sys
from pathlib import Path
from typing import Sequence

from .core import evaluate_video, render_timeline_plot, train_model

logger = logging.getLogger(__name__)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="physlint",
        description="Evaluate the physical plausibility of AI-generated videos.",
    )
    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="INFO",
        help="Logging verbosity level (default: INFO).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    evaluate_parser = subparsers.add_parser(
        "evaluate",
        help="Score a video and report potential physics anomalies.",
    )
    evaluate_parser.add_argument("--video", required=True, type=Path, help="Path to an MP4 or other video file.")
    evaluate_parser.add_argument(
        "--checkpoint",
        type=Path,
        default=None,
        help="Path to a trained physics backend checkpoint.",
    )
    evaluate_parser.add_argument("--json", action="store_true", help="Print structured JSON output.")

    train_parser = subparsers.add_parser(
        "train",
        help="Train the latent physics backend on normal videos and save a checkpoint.",
    )
    train_parser.add_argument("--videos", nargs="+", required=True, type=Path, help="Normal training videos.")
    train_parser.add_argument(
        "--checkpoint",
        type=Path,
        default=None,
        help="Output checkpoint path. Defaults to .physlint/physics_backend.npz.",
    )

    collect_parser = subparsers.add_parser(
        "collect",
        help="Download videos from YouTube URLs or a dataset manifest.",
    )
    collect_parser.add_argument("--youtube", nargs="*", default=[], help="YouTube video URLs to download.")
    collect_parser.add_argument("--manifest", type=Path, default=None, help="JSON or YAML manifest describing videos.")
    collect_parser.add_argument("--output-dir", type=Path, required=True, help="Directory where videos will be saved.")

    plot_parser = subparsers.add_parser(
        "plot",
        help="Render the latent error timeline to a PNG file.",
    )
    plot_parser.add_argument("--video", required=True, type=Path, help="Path to an MP4 or other video file.")
    plot_parser.add_argument(
        "--checkpoint",
        type=Path,
        default=None,
        help="Path to a trained physics backend checkpoint.",
    )
    plot_parser.add_argument("--output", required=True, type=Path, help="Path to the PNG file to create.")

    doctor_parser = subparsers.add_parser(
        "doctor",
        help="Check whether the PhysLint scaffold is installed correctly.",
    )
    doctor_parser.add_argument("--video", type=Path, help="Optional video path used for a quick smoke test.")
    doctor_parser.add_argument(
        "--checkpoint",
        type=Path,
        default=None,
        help="Path to a trained physics backend checkpoint.",
    )
    doctor_parser.add_argument("--json", action="store_true", help="Print structured JSON output.")

    ui_parser = subparsers.add_parser(
        "ui",
        help="Launch the Gradio web interface.",
    )
    ui_parser.add_argument("--host", default="127.0.0.1", help="Host to bind the web server to.")
    ui_parser.add_argument("--port", type=int, default=7860, help="Port to bind the web server to.")
    ui_parser.add_argument("--share", action="store_true", help="Create a public Gradio share link.")
    ui_parser.add_argument(
        "--checkpoint",
        type=Path,
        default=None,
        help="Path to a trained physics backend checkpoint.",
    )

    return parser


def format_result(result) -> str:
    lines = [f"Physics Score: {result.score}/100"]
    if result.has_anomaly:
        start = _format_seconds(result.anomaly_start_seconds)
        end = _format_seconds(result.anomaly_end_seconds)
        lines.append(f"Warning: Physics anomaly detected between {start}s and {end}s.")
    else:
        lines.append("No obvious anomaly detected.")
    if result.timeline:
        peak = max(result.timeline, key=lambda point: point.error)
        lines.append(f"Peak latent error: {peak.error:.3f} at t={_format_seconds(float(peak.second))}.")
    lines.extend(result.notes)
    return "\n".join(lines)


def format_json(result) -> str:
    return json.dumps(result.to_dict(), indent=2, sort_keys=True)


def _format_seconds(value: float | None) -> str:
    if value is None:
        return "n/a"
    whole_seconds = int(value)
    minutes, seconds = divmod(whole_seconds, 60)
    return f"{minutes}:{seconds:02d}" if minutes else f"0:{seconds:02d}"


def main(argv: Sequence[str] | None = None) -> int:
    """Main entry point for the PhysLint CLI.
    
    Args:
        argv: Command-line arguments (defaults to sys.argv if None).
        
    Returns:
        Exit code (0 for success, non-zero for error).
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, args.log_level),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)],
    )
    logger.debug(f"PhysLint CLI started with command: {args.command}")

    try:
        if args.command == "evaluate":
            logger.info(f"Evaluating video: {args.video}")
            result = evaluate_video(args.video, checkpoint_path=args.checkpoint)
            logger.debug(f"Evaluation complete: score={result.score}, anomaly={result.has_anomaly}")
            print(format_json(result) if args.json else format_result(result))
            return 0

        if args.command == "train":
            logger.info(f"Training on {len(args.videos)} video(s)")
            checkpoint_path = train_model(args.videos) if args.checkpoint is None else train_model(args.videos, checkpoint_path=args.checkpoint)
            logger.info(f"Training complete, checkpoint saved to: {checkpoint_path}")
            print(f"Wrote checkpoint to {checkpoint_path}")
            return 0

        if args.command == "collect":
            from .ingest import download_manifest, download_youtube_videos

            logger.info("Starting video collection")
            ingested = []
            if args.youtube:
                logger.debug(f"Downloading {len(args.youtube)} YouTube video(s)")
                ingested.extend(download_youtube_videos(args.youtube, output_dir=args.output_dir))
            if args.manifest is not None:
                logger.debug(f"Downloading from manifest: {args.manifest}")
                ingested.extend(download_manifest(args.manifest, output_dir=args.output_dir))
            if not ingested:
                logger.error("No videos provided (YouTube URLs or manifest)")
                parser.error("Provide at least one YouTube URL or a manifest.")
            logger.info(f"Downloaded {len(ingested)} video(s)")
            for item in ingested:
                print(f"Downloaded {item.path} from {item.source}")
            return 0

        if args.command == "plot":
            logger.info(f"Generating plot for video: {args.video}")
            result = evaluate_video(args.video, checkpoint_path=args.checkpoint)
            output_path = render_timeline_plot(result, args.output)
            logger.info(f"Plot saved to: {output_path}")
            print(f"Wrote plot to {output_path}")
            return 0

        if args.command == "doctor":
            logger.debug("Running doctor diagnostics")
            if args.video is None:
                message = {
                    "status": "ok",
                    "message": "PhysLint scaffold is installed. Train a checkpoint with `physlint train` before evaluating.",
                }
                logger.info("Doctor: scaffold OK, no checkpoint test performed")
                print(json.dumps(message, indent=2, sort_keys=True) if args.json else message["message"])
                return 0
            logger.info(f"Doctor: running smoke test on video: {args.video}")
            result = evaluate_video(args.video, checkpoint_path=args.checkpoint)
            logger.info(f"Doctor: smoke test passed (score={result.score})")
            print(format_json(result) if args.json else format_result(result))
            return 0

        if args.command == "ui":
            from .web import launch_ui

            logger.info(f"Launching UI on {args.host}:{args.port}")
            launch_ui(host=args.host, port=args.port, share=args.share, checkpoint_path=args.checkpoint)
            return 0

        logger.error(f"Unknown command: {args.command}")
        parser.error(f"Unknown command: {args.command}")
        return 2
    
    except Exception as e:
        logger.exception(f"Fatal error: {e}")
        print(f"ERROR: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
