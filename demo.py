#!/usr/bin/env python3
"""
⚡ PhysLint Quick Demo
Run this to see PhysLint in action with synthetic videos.
"""

if __name__ == "__main__":
    import sys
    from pathlib import Path
    
    root = Path(".").resolve()
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
    
    import numpy as np
    import imageio
    from physlint import core
    
    print("\n" + "="*70)
    print(" 🎬 PhysLint Quick Demo - Automatic Video Anomaly Detection")
    print("="*70 + "\n")
    
    # Create temp directory
    demo_dir = Path("demo_videos")
    demo_dir.mkdir(exist_ok=True)
    
    def create_video(path, name, anomalous=False):
        """Create a simple synthetic video."""
        print(f"  📹 Generating {name}...", end=" ", flush=True)
        writer = imageio.get_writer(str(path), fps=10)
        
        for i in range(30):
            img = np.ones((64, 64, 3), dtype=np.uint8) * 128
            shift = int(i % 32)
            img[:, shift:shift+20] = 200
            
            if anomalous and 10 <= i <= 15:
                img[::2, ::2] = 0
            
            writer.append_data(img)
        
        writer.close()
        print("✓")
    
    # Generate videos
    print("1️⃣ Generating training videos (normal content)...")
    create_video(demo_dir / "normal_1.mp4", "normal_1.mp4")
    create_video(demo_dir / "normal_2.mp4", "normal_2.mp4")
    create_video(demo_dir / "normal_3.mp4", "normal_3.mp4")
    
    print("\n2️⃣ Generating test videos...")
    create_video(demo_dir / "test_clean.mp4", "test_clean.mp4", anomalous=False)
    create_video(demo_dir / "test_corrupted.mp4", "test_corrupted.mp4", anomalous=True)
    
    # Train model
    print("\n3️⃣ Training anomaly detection model...")
    train_videos = [
        str(demo_dir / "normal_1.mp4"),
        str(demo_dir / "normal_2.mp4"),
        str(demo_dir / "normal_3.mp4"),
    ]
    checkpoint = ".physlint/demo_model.npz"
    core.train_model(train_videos, checkpoint_path=checkpoint)
    print("   ✓ Model trained and saved")
    
    # Evaluate clean video
    print("\n4️⃣ Testing on CLEAN video...")
    result_clean = core.evaluate_video(
        str(demo_dir / "test_clean.mp4"),
        checkpoint_path=checkpoint
    )
    print(f"   Score: {result_clean.score:.0f}/100")
    print(f"   Has Anomaly: {result_clean.has_anomaly}")
    
    # Evaluate corrupted video
    print("\n5️⃣ Testing on CORRUPTED video...")
    result_corrupt = core.evaluate_video(
        str(demo_dir / "test_corrupted.mp4"),
        checkpoint_path=checkpoint
    )
    print(f"   Score: {result_corrupt.score:.0f}/100")
    print(f"   Has Anomaly: {result_corrupt.has_anomaly}")
    if result_corrupt.has_anomaly:
        print(f"   Detected at: {result_corrupt.anomaly_start_seconds}s")
    
    # Results
    print("\n" + "="*70)
    success = (result_clean.score > result_corrupt.score and 
               not result_clean.has_anomaly and
               result_corrupt.has_anomaly)
    
    if success:
        print("✅ SUCCESS - PhysLint correctly detected anomalies!")
    else:
        print("⚠️  Demo completed (results may vary on synthetic data)")
    
    print("="*70)
    print("\n📚 Next Steps:")
    print("  • See README.md for detailed usage")
    print("  • Try: physlint train your_video_1.mp4 your_video_2.mp4 ...")
    print("  • Try: physlint evaluate your_test_video.mp4")
    print("  • Try: physlint ui  (opens web interface)")
    print("\n")
