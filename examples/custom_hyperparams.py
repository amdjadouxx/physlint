#!/usr/bin/env python3
"""
Example 3: Custom hyperparameters for different use cases
"""

from physlint import core

# Small model: fast inference, less memory
print("Training small model (fast)...")
core.train_model(
    ['normal_1.mp4', 'normal_2.mp4', 'normal_3.mp4'],
    checkpoint_path='.physlint/model_small.npz',
    frame_size=12,
    latent_dim=8,
    context_size=2,
)

# Medium model: balanced
print("Training medium model (balanced)...")
core.train_model(
    ['normal_1.mp4', 'normal_2.mp4', 'normal_3.mp4'],
    checkpoint_path='.physlint/model_medium.npz',
    frame_size=16,
    latent_dim=12,
    context_size=3,
)

# Large model: better accuracy, slower
print("Training large model (accurate)...")
core.train_model(
    ['normal_1.mp4', 'normal_2.mp4', 'normal_3.mp4'],
    checkpoint_path='.physlint/model_large.npz',
    frame_size=20,
    latent_dim=24,
    context_size=5,
)

# Compare on same test video
test_video = 'test.mp4'

print(f"\nEvaluating {test_video}:")
for name, checkpoint in [
    ('Small', '.physlint/model_small.npz'),
    ('Medium', '.physlint/model_medium.npz'),
    ('Large', '.physlint/model_large.npz'),
]:
    result = core.evaluate_video(test_video, checkpoint_path=checkpoint)
    print(f"  {name:8s}: score={result.score:3.0f}, anomaly={result.has_anomaly}")

print("\nNote: Larger models may detect subtle anomalies that smaller models miss.")
