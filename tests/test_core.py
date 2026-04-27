from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import imageio.v2 as imageio
import numpy as np

from physlint.cli import main as cli_main
from physlint.core import evaluate_video, train_model
from physlint.web import analyze_video_file


class EvaluateVideoTests(unittest.TestCase):
    def test_trained_backend_scores_normal_video(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            checkpoint_path = self._train_checkpoint(Path(temp_dir))
            video_path = Path(temp_dir) / "normal_scene_eval.mp4"
            self._write_motion_video(video_path, shift=1, anomalous=False)

            result = evaluate_video(video_path, checkpoint_path=checkpoint_path)

        self.assertIsInstance(result.score, int)
        self.assertFalse(result.has_anomaly)
        self.assertIsNone(result.anomaly_start_seconds)
        self.assertIsNone(result.anomaly_end_seconds)
        self.assertGreaterEqual(result.score, 65)
        self.assertLessEqual(result.score, 100)
        self.assertGreaterEqual(result.frame_count or 0, 10)
        self.assertGreater(result.fps or 0.0, 0.0)
        self.assertGreater(len(result.timeline), 1)
        self.assertIsNotNone(result.peak_error_point)

    def test_trained_backend_detects_anomaly(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            checkpoint_path = self._train_checkpoint(Path(temp_dir))
            video_path = Path(temp_dir) / "collision_scene_eval.mp4"
            self._write_motion_video(video_path, shift=1, anomalous=True)

            result = evaluate_video(video_path, checkpoint_path=checkpoint_path)

        self.assertTrue(result.has_anomaly)
        self.assertEqual(result.anomaly_start_seconds, 2.0)
        self.assertEqual(result.anomaly_end_seconds, 3.0)
        self.assertGreater(result.score, 0)
        self.assertLess(result.score, 65)
        self.assertGreater(len(result.timeline), 2)
        self.assertEqual(result.peak_error_point.second, 2)
        self.assertGreater(result.peak_error_point.error, result.timeline[1].error)

    def test_cli_train_writes_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            training_videos = [temp_path / f"train_{index}.mp4" for index in range(3)]
            for index, video_path in enumerate(training_videos):
                self._write_motion_video(video_path, shift=index, anomalous=False)
            checkpoint_path = temp_path / "model.npz"

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                exit_code = cli_main(["train", "--videos", *[str(path) for path in training_videos], "--checkpoint", str(checkpoint_path)])

            self.assertEqual(exit_code, 0)
            self.assertTrue(checkpoint_path.exists())
            self.assertGreater(checkpoint_path.stat().st_size, 0)
            self.assertIn("Wrote checkpoint", buffer.getvalue())

    def test_cli_json_output_with_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            checkpoint_path = self._train_checkpoint(Path(temp_dir))
            video_path = Path(temp_dir) / "normal_scene.mp4"
            self._write_motion_video(video_path, shift=1, anomalous=False)
            expected_score = evaluate_video(video_path, checkpoint_path=checkpoint_path).score

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                exit_code = cli_main([
                    "evaluate",
                    "--video",
                    str(video_path),
                    "--checkpoint",
                    str(checkpoint_path),
                    "--json",
                ])

        self.assertEqual(exit_code, 0)
        payload = json.loads(buffer.getvalue())
        self.assertEqual(payload["score"], expected_score)
        self.assertIn("timeline", payload)
        self.assertEqual(payload["frame_count"], 12)

    def test_cli_plot_writes_png(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            checkpoint_path = self._train_checkpoint(Path(temp_dir))
            video_path = Path(temp_dir) / "toy_glitch.mp4"
            output_path = Path(temp_dir) / "plot.png"
            self._write_motion_video(video_path, shift=1, anomalous=True)

            buffer = io.StringIO()
            with redirect_stdout(buffer):
                exit_code = cli_main([
                    "plot",
                    "--video",
                    str(video_path),
                    "--checkpoint",
                    str(checkpoint_path),
                    "--output",
                    str(output_path),
                ])

            self.assertEqual(exit_code, 0)
            self.assertTrue(output_path.exists())
            self.assertGreater(output_path.stat().st_size, 0)
            self.assertIn("Wrote plot", buffer.getvalue())

    def test_web_analysis_returns_summary_plot_and_json(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            checkpoint_path = self._train_checkpoint(Path(temp_dir))
            video_path = Path(temp_dir) / "collision_scene.mp4"
            output_dir = Path(temp_dir) / "web"
            self._write_motion_video(video_path, shift=1, anomalous=True)

            summary, plot_path, payload = analyze_video_file(
                video_path,
                output_dir=output_dir,
                checkpoint_path=checkpoint_path,
            )

            self.assertIn("Physics Score", summary)
            self.assertTrue(Path(plot_path).exists())
            self.assertGreater(Path(plot_path).stat().st_size, 0)
            self.assertTrue(payload["timeline"])
            self.assertEqual(payload["anomaly_start_seconds"], 2.0)

    def test_evaluate_requires_checkpoint(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            video_path = Path(temp_dir) / "normal_scene.mp4"
            self._write_motion_video(video_path, shift=1, anomalous=False)

            with self.assertRaises(FileNotFoundError):
                evaluate_video(video_path, checkpoint_path=Path(temp_dir) / "missing.npz")

    def _train_checkpoint(self, temp_path: Path) -> Path:
        training_videos = [temp_path / f"train_{index}.mp4" for index in range(3)]
        for index, video_path in enumerate(training_videos):
            self._write_motion_video(video_path, shift=index, anomalous=False)

        checkpoint_path = temp_path / "trained_backend.npz"
        return train_model([str(path) for path in training_videos], checkpoint_path=checkpoint_path)

    @staticmethod
    def _write_motion_video(path: Path, *, shift: int, anomalous: bool) -> None:
        with imageio.get_writer(str(path), fps=4) as writer:
            for frame_index in range(12):
                frame = np.zeros((64, 64, 3), dtype=np.uint8)
                left = min(28, (frame_index * 2) + shift)
                frame[16:48, left:left + 32] = 180
                if anomalous and frame_index == 8:
                    frame[:] = 0
                    frame[4:36, 24:56] = 255
                writer.append_data(frame)


if __name__ == "__main__":
    unittest.main()
