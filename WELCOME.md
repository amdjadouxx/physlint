<!-- First-time visitor welcome message (auto-shows in README) -->

# 🎯 Welcome to PhysLint!

> **Automatic video anomaly detection for AI-generated content, deepfakes, and quality control**

[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Tests Passing](https://img.shields.io/badge/tests-8%2F8%20passing-green.svg)](#-testing)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## 🚀 Try It Now (2 minutes)

```bash
# Install
pip install physlint

# Quick demo
physlint demo

# Or your own videos
physlint train normal_1.mp4 normal_2.mp4 normal_3.mp4
physlint evaluate test_video.mp4
```

That's it! You have a trained anomaly detector. 🎉

---

## ⭐ Why PhysLint?

| Feature | PhysLint | Others |
|---------|----------|--------|
| 📦 **Setup** | 2 minutes | Hours of tuning |
| 💾 **Size** | ~1 MB | 100+ MB models |
| ⚡ **Speed** | Real-time on CPU | GPU required |
| 🎓 **Learning Curve** | Beginner-friendly | Steep |
| 🔧 **Customizable** | Yes | Limited |

---

## 📚 Quick Links

- **[Getting Started](GETTING_STARTED.md)** - 5-minute tutorial
- **[Full Documentation](README.md)** - Comprehensive guide
- **[Examples](examples/)** - Code samples
- **[Contributing](CONTRIBUTING.md)** - Help us improve
- **[Issues](https://github.com/yourusername/physlint/issues)** - Report bugs or request features

---

## 🤝 Interested in Contributing?

We'd love your help! Whether it's:
- 🐛 Bug fixes
- ✨ New features
- 📚 Documentation
- 🎨 Examples

Check out [CONTRIBUTING.md](CONTRIBUTING.md) to get started.

---

## 📖 How It Works

```
1. Train on normal videos
   ↓
2. Learn what normal looks like (SVD + regression)
   ↓
3. Score new videos against learned baseline
   ↓
4. Anomalies = deviations from normal
```

Simple, interpretable, fast.

---

## 🎬 Real-World Use Cases

- ✅ AI-generated video quality control
- ✅ Deepfake detection
- ✅ Video compression artifacts
- ✅ Rendering errors
- ✅ Encoding issues

---

## 📊 Project Status

- **Version:** 1.0.0 (Production Ready)
- **Tests:** 8/8 Passing ✅
- **Coverage:** 74%
- **Python:** 3.11+
- **OS:** Windows, Mac, Linux

---

## 🎓 Learn by Doing

### 1️⃣ Quick Demo (Synthetic Videos)
```bash
python demo.py
```

### 2️⃣ Real Example (Your Videos)
```bash
# Download or create your videos
# Then train and evaluate
physlint train your_videos/*.mp4
physlint evaluate test_video.mp4
physlint ui  # Open web interface
```

### 3️⃣ Python API
```python
from physlint import core

# Train
core.train_model(['normal_1.mp4', 'normal_2.mp4', 'normal_3.mp4'])

# Evaluate
result = core.evaluate_video('test_video.mp4')
print(f"Score: {result.score}/100, Anomaly: {result.has_anomaly}")
```

---

## 🚀 Getting Help

| Question | Answer |
|----------|--------|
| How do I install PhysLint? | See [GETTING_STARTED.md](GETTING_STARTED.md) |
| What videos should I use? | 3+ "normal" videos without anomalies |
| What if my videos are short? | Combine multiple videos or capture longer sequences |
| How do I interpret results? | 0-100 score (higher = more normal); has_anomaly is binary |
| Can I use my own model? | Yes! Train on your data with custom hyperparameters |

---

## ⭐ Star This Project!

If PhysLint is useful to you, please consider starring this repository! It helps others discover the project.

[![GitHub stars](https://img.shields.io/github/stars/yourusername/physlint?style=social)](https://github.com/yourusername/physlint)

---

**Ready to start?** → [Getting Started](GETTING_STARTED.md)

**Questions?** → [Open an issue](https://github.com/yourusername/physlint/issues) or [start a discussion](https://github.com/yourusername/physlint/discussions)
