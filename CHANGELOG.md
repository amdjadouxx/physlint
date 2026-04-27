# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-04-28

### Added
- ⭐ Initial public release on GitHub
- Professional README with badges and examples
- Contributing guidelines and issue templates
- GitHub Actions CI/CD pipeline (tests on Python 3.11+)
- Pull request templates
- Setup.py and pyproject.toml for pip installation
- Example scripts for common use cases
- `.github/workflows/` for automated testing

### Features (Stable)
- ✅ SVD + ridge regression anomaly detection
- ✅ CLI with train/evaluate/plot/ui/doctor commands
- ✅ Python API (physlint.core)
- ✅ Gradio web UI (http://localhost:7860)
- ✅ Batch evaluation and reporting
- ✅ JSON output for CI/CD integration
- ✅ 8/8 comprehensive unit tests
- ✅ 100% backward compatible

## [0.2.0] - 2026-04-27

### Added

- Production-ready packaging and deployment guides (DEPLOYMENT.md)
- Comprehensive logging across CLI and core modules
- Docker containerization support (Dockerfile)
- Pinned dependency list (requirements-lock.txt) for reproducible builds
- Health check command (`physlint doctor`) for monitoring
- Batch evaluation and reporting script (scripts/generate_report.py)
- Auto-retraining capability when evaluation scores are low
- Support for video collection from YouTube and HTTP manifests via yt-dlp
- JSON output format for integration with CI/CD pipelines
- Timeline visualization (PNG plots) of latent prediction errors
- Gradio web UI for interactive video evaluation

### Changed

- Upgraded pyproject.toml with complete production metadata and classifiers
- Improved CLI argument handling with `--log-level` parameter
- Enhanced error handling with proper exception logging
- Updated README with evaluation workflow and results

### Fixed

- Test coverage for core evaluation and training pipelines
- BOM handling for Windows-generated JSON manifests
- Gradio constructor warnings and UI stability

## [0.1.0] - 2026-04-01

### Added

- Initial PoC implementation of physics linter backend
- Lightweight latent-space anomaly detection model
- Frame-by-frame video analysis pipeline
- Checkpoint save/load for trained backends
- CLI interface for evaluate, train, and plot commands
- Unit tests for core functionality
- README with basic usage examples

### Notes

- Linear predictor backend (ridge regression)
- Simple feature extraction (frame resizing and flattening)
- PCA-like projection via SVD for latent space

---

## Unreleased (Roadmap)

### Planned for v0.3.0

- [ ] Deeper self-supervised encoder (V-JEPA-inspired architecture)
- [ ] SIGReg-style temporal regularization
- [ ] CUDA/GPU acceleration support
- [ ] Real-time video streaming support
- [ ] Model versioning and rollback in production
- [ ] OpenTelemetry integration for observability
- [ ] REST API server (FastAPI)
- [ ] Enhanced dataset with 100+ curated videos

### Planned for v1.0.0

- [ ] Stable production release
- [ ] Official PyPI publication
- [ ] Commercial support tier
- [ ] Multi-model ensemble evaluation
- [ ] Anomaly explanation module (saliency maps)

---

## Security

### Known Issues

None at this time. Please report security vulnerabilities to security@physlint.dev.

### Dependency Updates

- Monitor yt-dlp for breaking changes (rapid update cycle)
- Keep Gradio updated for web UI stability
- Regularly pin NumPy/Pillow for consistent frame processing

---

## Migration Guide

### From 0.1.0 to 0.2.0

1. **Checkpoint compatibility**: Checkpoints trained on v0.1.0 are compatible with v0.2.0
2. **CLI changes**: No breaking changes; old scripts will continue to work
3. **Logging**: Enable with `--log-level DEBUG` (new flag, optional)
4. **Environment**: Consider using `requirements-lock.txt` for reproducible environments

---

## Contributors

- PhysLint Contributors

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.
