"""PhysLint: A lightweight physics plausibility linter for AI-generated videos.

PhysLint evaluates videos by learning normal motion patterns from training data,
then scoring new videos based on latent prediction error. It provides anomaly
localization and a REST/CLI interface for video evaluation.

Example:
    ```python
    from physlint import evaluate_video, train_model
    
    # Train on normal videos
    train_model(['normal1.mp4', 'normal2.mp4'], checkpoint_path='.physlint/model.npz')
    
    # Evaluate a video
    result = evaluate_video('test.mp4', checkpoint_path='.physlint/model.npz')
    print(f'Score: {result.score}/100')
    ```
"""

import logging
from .core import EvaluationResult, evaluate_video, train_model

__all__ = ["EvaluationResult", "evaluate_video", "train_model"]
__version__ = "0.2.0"

# Configure root logger
logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())

# Expose logger for users
getLogger = logging.getLogger
