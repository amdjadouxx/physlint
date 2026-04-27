from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence

import imageio.v2 as imageio
import numpy as np
from PIL import Image


DEFAULT_CHECKPOINT_PATH = Path(".physlint") / "physics_backend.npz"


@dataclass(frozen=True)
class PhysicsBackend:
    feature_mean: np.ndarray
    projection: np.ndarray
    predictor: np.ndarray
    residual_center: float
    residual_scale: float
    frame_size: int
    latent_dim: int
    context_size: int

    @classmethod
    def train(
        cls,
        video_paths: Sequence[str | Path],
        *,
        frame_size: int = 16,
        latent_dim: int = 12,
        context_size: int = 3,
        ridge: float = 1e-2,
    ) -> "PhysicsBackend":
        normalized_paths = [Path(video_path) for video_path in video_paths]
        if not normalized_paths:
            raise ValueError("At least one training video is required.")

        training_series: list[tuple[float, np.ndarray]] = []
        feature_rows: list[np.ndarray] = []

        for video_path in normalized_paths:
            fps, frames = _load_video_feature_series(video_path, frame_size=frame_size)
            if len(frames) < context_size + 1:
                raise ValueError(f"Training video is too short for context size {context_size}: {video_path}")
            training_series.append((fps, frames))
            feature_rows.extend(frames)

        feature_matrix = np.vstack(feature_rows)
        feature_mean = feature_matrix.mean(axis=0)
        centered = feature_matrix - feature_mean

        _, _, vt = np.linalg.svd(centered, full_matrices=False)
        effective_latent_dim = max(1, min(latent_dim, vt.shape[0], vt.shape[1]))
        projection = vt[:effective_latent_dim].T.astype(np.float32)

        latent_series: list[tuple[float, np.ndarray]] = []
        context_rows: list[np.ndarray] = []
        target_rows: list[np.ndarray] = []

        for fps, frames in training_series:
            latents = _project_frames(frames, feature_mean, projection)
            latent_series.append((fps, latents))
            for index in range(context_size, len(latents)):
                context_rows.append(_build_context(latents[index - context_size : index]))
                target_rows.append(latents[index])

        if not context_rows:
            raise ValueError("Training corpus did not yield enough temporal context samples.")

        X = np.vstack(context_rows)
        Y = np.vstack(target_rows)
        regularizer = ridge * np.eye(X.shape[1], dtype=np.float32)
        predictor = np.linalg.solve(X.T @ X + regularizer, X.T @ Y).astype(np.float32)

        residuals = []
        for _, latents in latent_series:
            residuals.extend(_prediction_residuals(latents, predictor, context_size=context_size))

        residual_array = np.asarray(residuals, dtype=np.float32)
        residual_center = float(np.median(residual_array))
        residual_scale = float(np.median(np.abs(residual_array - residual_center)) * 1.4826)
        if residual_scale <= 1e-6:
            residual_scale = float(np.std(residual_array) or 1.0)
        residual_scale = max(residual_scale, 0.02)

        return cls(
            feature_mean=feature_mean.astype(np.float32),
            projection=projection,
            predictor=predictor,
            residual_center=residual_center,
            residual_scale=residual_scale,
            frame_size=frame_size,
            latent_dim=effective_latent_dim,
            context_size=context_size,
        )

    @classmethod
    def load(cls, checkpoint_path: str | Path) -> "PhysicsBackend":
        path = Path(checkpoint_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Physics backend checkpoint not found: {path}. Run `physlint train` first."
            )

        with np.load(path, allow_pickle=False) as data:
            return cls(
                feature_mean=data["feature_mean"],
                projection=data["projection"],
                predictor=data["predictor"],
                residual_center=float(data["residual_center"]),
                residual_scale=float(data["residual_scale"]),
                frame_size=int(data["frame_size"]),
                latent_dim=int(data["latent_dim"]),
                context_size=int(data["context_size"]),
            )

    def save(self, checkpoint_path: str | Path) -> Path:
        path = Path(checkpoint_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        np.savez_compressed(
            path,
            feature_mean=self.feature_mean,
            projection=self.projection,
            predictor=self.predictor,
            residual_center=np.array(self.residual_center, dtype=np.float32),
            residual_scale=np.array(self.residual_scale, dtype=np.float32),
            frame_size=np.array(self.frame_size, dtype=np.int32),
            latent_dim=np.array(self.latent_dim, dtype=np.int32),
            context_size=np.array(self.context_size, dtype=np.int32),
        )
        return path

    def analyze(self, video_path: str | Path) -> dict[str, Any]:
        path = Path(video_path)
        if not path.exists():
            raise FileNotFoundError(f"Video file not found: {path}")
        if not path.is_file():
            raise IsADirectoryError(f"Expected a video file, got a directory: {path}")

        fps, frames = _load_video_feature_series(path, frame_size=self.frame_size)
        if len(frames) < self.context_size + 1:
            raise ValueError(f"Video does not contain enough frames to analyze: {path}")

        latents = _project_frames(frames, self.feature_mean, self.projection)
        residual_points = _prediction_residual_points(latents, self.predictor, self.context_size)
        if not residual_points:
            raise ValueError(f"Video does not contain enough predictive context: {path}")

        timeline_accumulator: dict[int, list[float]] = {}
        for frame_index, residual in residual_points:
            second = int(frame_index / fps)
            timeline_accumulator.setdefault(second, []).append(residual)

        timeline = tuple(
            (second, round(float(np.max(samples)), 3))
            for second, samples in sorted(timeline_accumulator.items())
        )
        if not timeline:
            raise ValueError(f"Video does not yield any timeline points: {path}")

        peak_second, peak_error = max(timeline, key=lambda item: item[1])
        error_values = np.asarray([error for _, error in timeline], dtype=np.float32)
        mean_error = float(error_values.mean())
        baseline = float(np.median(error_values))
        robust_spread = float(np.median(np.abs(error_values - baseline)) * 1.4826)
        robust_spread = max(robust_spread, self.residual_scale, 0.03)
        
        # Balanced anomaly threshold: baseline + 4.5 sigma
        # Detects real anomalies while reducing false positives
        anomaly_threshold = baseline + max(0.10, 4.5 * robust_spread)
        anomaly_seconds = [second for second, error in timeline if error >= anomaly_threshold]
        if anomaly_seconds:
            anomaly_start_seconds: float | None = float(min(anomaly_seconds))
            anomaly_end_seconds: float | None = float(max(anomaly_seconds) + 1)
        else:
            anomaly_start_seconds = None
            anomaly_end_seconds = None

        peak_z = max(0.0, (peak_error - anomaly_threshold) / robust_spread)
        mean_z = max(0.0, (mean_error - baseline) / robust_spread)

        score = int(round(max(1.0, min(100.0, 100.0 - (peak_z * 10.0) - (mean_z * 3.0)))))
        if peak_error < anomaly_threshold:
            anomaly_start_seconds = None
            anomaly_end_seconds = None

        notes = (
            "Model backend: latent predictor trained on normal videos.",
            f"Calibration residual_center={self.residual_center:.4f}, residual_scale={self.residual_scale:.4f}.",
            f"Frame encoding: {self.frame_size}x{self.frame_size}, latent_dim={self.latent_dim}, context_size={self.context_size}.",
        )

        return {
            "score": score,
            "anomaly_start_seconds": anomaly_start_seconds,
            "anomaly_end_seconds": anomaly_end_seconds,
            "frame_count": len(frames),
            "fps": float(fps),
            "timeline": timeline,
            "notes": notes,
            "peak_second": peak_second,
            "peak_error": peak_error,
            "peak_z": peak_z,
        }


def train_checkpoint(
    video_paths: Sequence[str | Path],
    checkpoint_path: str | Path = DEFAULT_CHECKPOINT_PATH,
    *,
    frame_size: int = 16,
    latent_dim: int = 12,
    context_size: int = 3,
    ridge: float = 1e-2,
) -> Path:
    backend = PhysicsBackend.train(
        video_paths,
        frame_size=frame_size,
        latent_dim=latent_dim,
        context_size=context_size,
        ridge=ridge,
    )
    return backend.save(checkpoint_path)


def load_backend(checkpoint_path: str | Path = DEFAULT_CHECKPOINT_PATH) -> PhysicsBackend:
    return PhysicsBackend.load(checkpoint_path)


def analyze_video_with_checkpoint(video_path: str | Path, checkpoint_path: str | Path = DEFAULT_CHECKPOINT_PATH) -> dict[str, Any]:
    return load_backend(checkpoint_path).analyze(video_path)


def _load_video_feature_series(video_path: Path, *, frame_size: int) -> tuple[float, np.ndarray]:
    reader = imageio.get_reader(str(video_path))
    try:
        metadata = reader.get_meta_data()
        fps = float(metadata.get("fps") or 0.0)
        if not np.isfinite(fps) or fps <= 0:
            fps = 24.0

        frames: list[np.ndarray] = []
        for frame in reader:
            frames.append(_frame_to_feature(frame, frame_size=frame_size))

        if not frames:
            raise ValueError(f"Video does not contain any frames: {video_path}")

        return fps, np.vstack(frames)
    finally:
        reader.close()


def _frame_to_feature(frame: np.ndarray, *, frame_size: int) -> np.ndarray:
    """Extract features from frame: resized grayscale pixels."""
    array = np.asarray(frame, dtype=np.float32)
    
    # Convert to grayscale
    if array.ndim == 3:
        if array.shape[-1] > 3:
            array = array[..., :3]
        array = array.mean(axis=2)

    # Normalize to 0-1
    if array.max(initial=0.0) > 1.5:
        array = array / 255.0
    
    # Resize frame
    clipped = np.clip(array * 255.0, 0.0, 255.0).astype(np.uint8)
    image = Image.fromarray(clipped, mode="L")
    resized = image.resize((frame_size, frame_size), resample=Image.Resampling.BILINEAR)
    return np.asarray(resized, dtype=np.float32).reshape(-1) / 255.0


def _project_frames(frames: np.ndarray, feature_mean: np.ndarray, projection: np.ndarray) -> np.ndarray:
    centered = frames - feature_mean
    return centered @ projection


def _build_context(latent_window: np.ndarray) -> np.ndarray:
    return np.concatenate([latent_window.reshape(-1), np.array([1.0], dtype=np.float32)])


def _prediction_residual_points(latents: np.ndarray, predictor: np.ndarray, context_size: int) -> list[tuple[int, float]]:
    residual_points: list[tuple[int, float]] = []
    for frame_index in range(context_size, len(latents)):
        context = _build_context(latents[frame_index - context_size : frame_index])
        predicted = context @ predictor
        residual = float(np.linalg.norm(latents[frame_index] - predicted))
        residual_points.append((frame_index, residual))
    return residual_points


def _prediction_residuals(latents: np.ndarray, predictor: np.ndarray, context_size: int) -> list[float]:
    return [residual for _, residual in _prediction_residual_points(latents, predictor, context_size)]