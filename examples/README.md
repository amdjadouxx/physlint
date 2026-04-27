# PhysLint Examples

Quick start examples for common use cases.

## 1. Simple Train & Evaluate

```bash
python examples/simple_train_eval.py
```

Train on normal videos, then evaluate a test video.

## 2. Batch Processing

```bash
python examples/batch_processing.py
```

Process multiple videos and save results to JSON.

## 3. Custom Hyperparameters

```bash
python examples/custom_hyperparams.py
```

Compare small, medium, and large model configurations.

---

## Requirements

- Python 3.11+
- PhysLint installed (`pip install -e .`)
- Sample MP4 videos in your current directory or adjust paths in scripts

## Running Examples

Each example is standalone but requires training videos. Update the file paths to match your setup:

```python
# In any example file, replace:
['normal_1.mp4', 'normal_2.mp4', 'normal_3.mp4']

# With your actual video paths
```

## Learn More

- See [README.md](../README.md) for detailed documentation
- Check [CONTRIBUTING.md](../CONTRIBUTING.md) to contribute your own examples
