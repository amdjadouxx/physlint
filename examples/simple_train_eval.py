#!/usr/bin/env python3
"""
Example 1: Simple train and evaluate
"""

from physlint import core

# Train on normal videos (once)
print("Training model on normal videos...")
core.train_model(
    ['normal_video_1.mp4', 'normal_video_2.mp4', 'normal_video_3.mp4'],
    checkpoint_path='.physlint/my_model.npz'
)

# Evaluate a new video
print("\nEvaluating new video...")
result = core.evaluate_video(
    'test_video.mp4',
    checkpoint_path='.physlint/my_model.npz'
)

# Print results
print(f"\nScore: {result.score}/100")
print(f"Has anomaly: {result.has_anomaly}")
print(f"Timeline points: {len(result.timeline)}")

if result.has_anomaly:
    print(f"Anomaly detected from {result.anomaly_start_seconds}s to {result.anomaly_end_seconds}s")
