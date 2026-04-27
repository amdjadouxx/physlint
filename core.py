from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .model_backend import DEFAULT_CHECKPOINT_PATH, analyze_video_with_checkpoint, train_checkpoint


@dataclass(frozen=True)
class TimelinePoint:
    second: int
    error: float


@dataclass(frozen=True)
class EvaluationResult:
    score: int
    anomaly_start_seconds: float | None
    anomaly_end_seconds: float | None
    frame_count: int | None = None
    fps: float | None = None
    timeline: tuple[TimelinePoint, ...] = ()
    notes: tuple[str, ...] = ()

    @property
    def has_anomaly(self) -> bool:
        return self.anomaly_start_seconds is not None and self.anomaly_end_seconds is not None

    def to_dict(self) -> dict[str, Any]:
        return {
            "score": self.score,
            "anomaly_start_seconds": self.anomaly_start_seconds,
            "anomaly_end_seconds": self.anomaly_end_seconds,
            "frame_count": self.frame_count,
            "fps": self.fps,
            "timeline": [{"second": point.second, "error": point.error} for point in self.timeline],
            "notes": list(self.notes),
        }

    @property
    def peak_error_point(self) -> TimelinePoint | None:
        if not self.timeline:
            return None
        return max(self.timeline, key=lambda point: point.error)


def evaluate_video(video_path: str | Path, checkpoint_path: str | Path | None = None) -> EvaluationResult:
    payload = analyze_video_with_checkpoint(video_path, checkpoint_path or DEFAULT_CHECKPOINT_PATH)

    return EvaluationResult(
        score=payload["score"],
        anomaly_start_seconds=payload["anomaly_start_seconds"],
        anomaly_end_seconds=payload["anomaly_end_seconds"],
        frame_count=payload["frame_count"],
        fps=payload["fps"],
        timeline=tuple(TimelinePoint(second=second, error=error) for second, error in payload["timeline"]),
        notes=tuple(payload["notes"]),
    )


def train_model(
    video_paths: list[str | Path],
    checkpoint_path: str | Path = DEFAULT_CHECKPOINT_PATH,
    *,
    frame_size: int = 16,
    latent_dim: int = 12,
    context_size: int = 3,
    ridge: float = 1e-2,
) -> Path:
    return train_checkpoint(
        video_paths,
        checkpoint_path=checkpoint_path,
        frame_size=frame_size,
        latent_dim=latent_dim,
        context_size=context_size,
        ridge=ridge,
    )


def render_timeline_plot(result: EvaluationResult, output_path: str | Path) -> Path:
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)

    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    seconds = [point.second for point in result.timeline]
    errors = [point.error for point in result.timeline]

    figure, axis = plt.subplots(figsize=(8, 4.5))
    axis.plot(seconds, errors, marker="o", linewidth=2, color="#b45309")
    axis.set_title("PhysLint latent error timeline")
    axis.set_xlabel("Second")
    axis.set_ylabel("Latent error")
    axis.grid(True, alpha=0.25)

    if result.has_anomaly:
        axis.axvspan(result.anomaly_start_seconds, result.anomaly_end_seconds, color="#dc2626", alpha=0.15)
        axis.annotate(
            "anomaly",
            xy=(result.anomaly_start_seconds, max(errors)),
            xytext=(result.anomaly_start_seconds, max(errors) + 0.08),
            color="#991b1b",
            arrowprops={"arrowstyle": "->", "color": "#991b1b"},
        )

    peak = result.peak_error_point
    if peak is not None:
        axis.scatter([peak.second], [peak.error], color="#1d4ed8", zorder=3)
        axis.annotate(
            f"peak={peak.error:.3f}",
            xy=(peak.second, peak.error),
            xytext=(peak.second + 0.2, peak.error + 0.03),
            color="#1d4ed8",
        )

    figure.tight_layout()
    figure.savefig(output, dpi=180)
    plt.close(figure)
    return output


