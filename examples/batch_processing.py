#!/usr/bin/env python3
"""
Example 2: Batch processing multiple videos
"""

import json
from pathlib import Path
from physlint import core

# Train once
checkpoint = '.physlint/batch_model.npz'
core.train_model(['normal_1.mp4', 'normal_2.mp4', 'normal_3.mp4'], checkpoint_path=checkpoint)

# Batch evaluate
videos_to_test = Path('videos_to_test').glob('*.mp4')
results = []

for video in videos_to_test:
    print(f"Evaluating {video.name}...")
    result = core.evaluate_video(str(video), checkpoint_path=checkpoint)
    
    results.append({
        'video': video.name,
        'score': result.score,
        'has_anomaly': result.has_anomaly,
        'anomaly_start': result.anomaly_start_seconds,
        'anomaly_end': result.anomaly_end_seconds,
    })

# Save results
with open('results.json', 'w') as f:
    json.dump(results, f, indent=2)

# Summary
print(f"\nProcessed {len(results)} videos")
anomalies = [r for r in results if r['has_anomaly']]
print(f"Anomalies detected: {len(anomalies)}")

for r in anomalies:
    print(f"  - {r['video']}: score={r['score']}, at {r['anomaly_start']}s")
