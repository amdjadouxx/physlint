#!/usr/bin/env python3
"""
Validate model checkpoint on specific videos and compare performances.
"""

import json
import logging
import sys
from pathlib import Path
from typing import Optional

root = Path(".").resolve()
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

from physlint import core

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


def validate_checkpoint(checkpoint_path: str | Path, video_paths: list[str | Path]) -> dict:
    """
    Validate a checkpoint on multiple videos.
    
    Returns:
        Dictionary with evaluation results for each video
    """
    checkpoint_path = Path(checkpoint_path)
    if not checkpoint_path.exists():
        raise FileNotFoundError(f"Checkpoint not found: {checkpoint_path}")

    logger.info(f"Validating checkpoint: {checkpoint_path}")
    logger.info(f"Evaluating {len(video_paths)} videos...\n")

    results = []
    scores = []
    anomalies_count = 0

    for video_path in video_paths:
        try:
            video_path = Path(video_path)
            logger.info(f"Processing: {video_path.name}")

            result = core.evaluate_video(str(video_path), checkpoint_path=str(checkpoint_path))

            result_dict = {
                "video": str(video_path),
                "score": result.score,
                "has_anomaly": result.has_anomaly,
                "anomaly_start": result.anomaly_start_seconds,
                "anomaly_end": result.anomaly_end_seconds,
                "peak_error": result.peak_error_point.error if result.peak_error_point else None,
                "peak_second": result.peak_error_point.second if result.peak_error_point else None,
                "frame_count": result.frame_count,
                "fps": result.fps,
                "timeline_length": len(result.timeline),
            }

            results.append(result_dict)
            scores.append(result.score)

            if result.has_anomaly:
                anomalies_count += 1
                logger.info(f"  ✓ Anomaly detected: score={result.score}, at {result.anomaly_start_seconds}s")
            else:
                logger.info(f"  ✓ Normal video: score={result.score}")

        except Exception as e:
            logger.warning(f"  ✗ Failed: {e}")
            results.append({"video": str(video_path), "error": str(e)})

    # Summary statistics
    logger.info(f"\n{'='*60}")
    logger.info("VALIDATION SUMMARY")
    logger.info(f"{'='*60}")

    if scores:
        logger.info(f"Total Videos: {len(results)}")
        logger.info(f"Successful: {len(scores)}")
        logger.info(f"Avg Score: {sum(scores) / len(scores):.1f}/100")
        logger.info(f"Score Range: {min(scores)}-{max(scores)}")
        logger.info(f"Anomalies Detected: {anomalies_count}/{len(scores)}")
    else:
        logger.error("No successful evaluations!")

    return {
        "checkpoint": str(checkpoint_path),
        "total_videos": len(results),
        "successful": len(scores),
        "avg_score": float(sum(scores) / len(scores)) if scores else 0.0,
        "min_score": int(min(scores)) if scores else 0,
        "max_score": int(max(scores)) if scores else 0,
        "anomalies_detected": anomalies_count,
        "results": results,
    }


def main():
    """Validate all available benchmark checkpoints."""
    from argparse import ArgumentParser

    parser = ArgumentParser(description="Validate checkpoint on videos")
    parser.add_argument("checkpoint", help="Path to .npz checkpoint file")
    parser.add_argument("videos", nargs="+", help="Video file paths to evaluate")
    parser.add_argument("--output", default="outputs/validation.json", help="Output JSON file")

    args = parser.parse_args()

    # Validate checkpoint
    validation = validate_checkpoint(args.checkpoint, args.videos)

    # Save results
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(validation, f, indent=2)

    logger.info(f"\n✓ Validation results saved to {output_path}")


if __name__ == "__main__":
    main()
