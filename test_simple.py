#!/usr/bin/env python3
"""
Test simple: génère vidéos synthétiques, entraîne le modèle, évalue.
Lance avec: python test_simple.py
"""

import sys
from pathlib import Path

root = Path(".").resolve()
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

import numpy as np
import imageio

from physlint import core

def create_test_video(path: Path, frames=30, anomalous=False):
    """Génère une vidéo synthétique (simple patterns)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    
    writer = imageio.get_writer(str(path), fps=10)
    
    for i in range(frames):
        # Frame simple: gradient + bruit
        img = np.ones((64, 64, 3), dtype=np.uint8) * 128
        
        # Ajoute pattern temporel normal
        shift = int(i % 32)
        img[:, shift:shift+20] = 200
        
        # Si anomalous, ajoute glitch
        if anomalous and 10 <= i <= 15:
            img[::2, ::2] = 0  # Corruption du frame
        
        writer.append_data(img)
    
    writer.close()
    print(f"✓ Vidéo créée: {path}")

def main():
    print("="*60)
    print("PhysLint - Test Simple")
    print("="*60)
    
    # Génère vidéos de test
    print("\n1️⃣ Génération des vidéos...")
    test_dir = Path("test_videos")
    test_dir.mkdir(exist_ok=True)
    
    create_test_video(test_dir / "train1.mp4", frames=30, anomalous=False)
    create_test_video(test_dir / "train2.mp4", frames=30, anomalous=False)
    create_test_video(test_dir / "train3.mp4", frames=30, anomalous=False)
    create_test_video(test_dir / "test_normal.mp4", frames=30, anomalous=False)
    create_test_video(test_dir / "test_anomaly.mp4", frames=30, anomalous=True)
    
    # Entraîne le modèle
    print("\n2️⃣ Entraînement du modèle...")
    train_videos = [
        str(test_dir / "train1.mp4"),
        str(test_dir / "train2.mp4"),
        str(test_dir / "train3.mp4"),
    ]
    checkpoint = ".physlint/test_model.npz"
    core.train_model(train_videos, checkpoint_path=checkpoint)
    print(f"✓ Modèle entraîné: {checkpoint}")
    
    # Évalue vidéo normale
    print("\n3️⃣ Évaluation vidéo NORMALE...")
    result_normal = core.evaluate_video(str(test_dir / "test_normal.mp4"), checkpoint_path=checkpoint)
    print(f"   Score: {result_normal.score:.0f}/100")
    print(f"   Anomalie: {result_normal.has_anomaly}")
    
    # Évalue vidéo avec anomalie
    print("\n4️⃣ Évaluation vidéo avec ANOMALIE...")
    result_anomaly = core.evaluate_video(str(test_dir / "test_anomaly.mp4"), checkpoint_path=checkpoint)
    print(f"   Score: {result_anomaly.score:.0f}/100")
    print(f"   Anomalie: {result_anomaly.has_anomaly}")
    if result_anomaly.has_anomaly:
        print(f"   Détectée à: {result_anomaly.anomaly_start_seconds}s")
    
    # Summary
    print("\n" + "="*60)
    if result_normal.score > result_anomaly.score:
        print("✅ SUCCÈS - Modèle fonctionne correctement")
        print(f"   Normal: {result_normal.score:.0f} > Anomalie: {result_anomaly.score:.0f}")
    else:
        print("⚠️  Résultats inverses (peut arriver avec données synthétiques)")
    print("="*60)

if __name__ == "__main__":
    main()
