# 📖 Getting Started

Welcome to PhysLint! 👋

This guide will help you get up and running in less than 5 minutes.

## What is PhysLint?

PhysLint automatically detects anomalies in videos by learning what "normal" looks like from your training set.

**Use cases:**
- 🤖 AI-generated video quality control
- 🎬 Studio render validation
- 🎥 Deepfake detection
- 📺 Video compression artifact detection

## ⚡ Super Quick Start (2 minutes)

### 1. Install
```bash
git clone https://github.com/yourusername/physlint.git
cd physlint
pip install -e .
```

### 2. Run Demo
```bash
python demo.py
```
This generates synthetic videos and shows PhysLint working end-to-end.

### 3. Try It Yourself
```bash
# Train on your own videos (once)
physlint train video1.mp4 video2.mp4 video3.mp4

# Evaluate any video
physlint evaluate test_video.mp4
```

Done! 🎉

---

## 📚 Full Documentation

- **[README.md](README.md)** - Comprehensive guide with examples
- **[CONTRIBUTING.md](CONTRIBUTING.md)** - How to contribute
- **[examples/](examples/)** - Code samples for common tasks

---

## 🎯 Common Tasks

### Train the Model
```bash
physlint train clean_1.mp4 clean_2.mp4 clean_3.mp4
```
Requires 3+ "normal" videos with no anomalies.

### Evaluate a Video
```bash
# Simple
physlint evaluate my_video.mp4

# Get JSON output
physlint evaluate my_video.mp4 --json

# Custom checkpoint
physlint evaluate my_video.mp4 --checkpoint .physlint/custom.npz
```

### Visualize Results
```bash
# Generate timeline plot
physlint plot outputs/eval.json -o timeline.png

# Launch interactive UI
physlint ui
```

### Batch Processing
```python
from physlint import core

for video in videos:
    result = core.evaluate_video(video)
    print(f"{video}: {result.score}/100")
```

---

## ❓ Troubleshooting

### "No such file: physics_backend.npz"
You need to train first:
```bash
physlint train your_videos/*.mp4
```

### "Video does not contain enough frames"
Your video is too short. Use videos with at least 5+ frames.

### "Module not found: imageio"
Install dependencies:
```bash
pip install -e .
```

---

## 🤝 Need Help?

- **Issues:** [GitHub Issues](https://github.com/yourusername/physlint/issues)
- **Discussions:** [GitHub Discussions](https://github.com/yourusername/physlint/discussions)
- **Email:** support@example.com

---

## 🚀 Next Steps

1. ✅ Run `python demo.py` to see it work
2. ✅ Read [README.md](README.md) for details
3. ✅ Try on your own videos
4. ✅ Share feedback or contribute!

---

**Happy anomaly hunting!** 🎬
