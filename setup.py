from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="physlint",
    version="1.0.0",
    author="PhysLint Contributors",
    description="Automatic physics anomaly detection for video",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/physlint",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering",
        "Topic :: Multimedia :: Video",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.11",
    install_requires=[
        "numpy>=1.24",
        "imageio>=2.9",
        "Pillow>=9.0",
        "matplotlib>=3.5",
        "gradio>=4.0",
        "scikit-learn>=1.0",
        "click>=8.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=23.0",
            "flake8>=5.0",
            "mypy>=1.0",
            "isort>=5.0",
        ],
        "youtube": [
            "yt-dlp>=2023.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "physlint=physlint.cli:main",
        ],
    },
)
