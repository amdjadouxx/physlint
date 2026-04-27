# Contributing to PhysLint

Thank you for your interest in contributing to PhysLint! This document provides guidelines and instructions for contributing.

## Code of Conduct

We are committed to providing a welcoming and inclusive environment for all contributors. Please read our [Code of Conduct](CODE_OF_CONDUCT.md) before participating.

## Getting Started

### Fork and Clone

```bash
git clone https://github.com/yourusername/physlint.git
cd physlint
```

### Set Up Development Environment

```bash
# Create virtual environment
python3.13 -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate

# Install with development dependencies
pip install -e ".[dev]"

# Verify setup
physlint doctor
pytest tests/
```

## Development Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature-name
# or for bug fixes
git checkout -b bugfix/issue-number-description
```

### 2. Make Changes

- Follow PEP 8 style guidelines (enforced by Black and Ruff)
- Add docstrings to all functions and modules
- Write tests for new functionality
- Update README if adding user-facing features

### 3. Format and Lint

```bash
# Format code with Black
black physlint tests

# Lint with Ruff
ruff check physlint tests

# Type check with mypy
mypy physlint
```

### 4. Run Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=physlint --cov-report=html

# Run specific test
pytest tests/test_core.py::EvaluateVideoTests::test_evaluate_requires_checkpoint -v
```

### 5. Commit and Push

```bash
git add physlint/ tests/ README.md
git commit -m "Add feature X

- Detailed description of changes
- Additional context or motivation
"
git push origin feature/your-feature-name
```

### 6. Create Pull Request

Push to GitHub and create a PR with:

- Clear title: "Add feature X" or "Fix bug Y"
- Detailed description of changes
- Reference any related issues (#123)
- Checklist:
  - [ ] Tests pass locally
  - [ ] Code is formatted with Black
  - [ ] Linting passes with Ruff
  - [ ] Docstrings added
  - [ ] README updated (if needed)

## Testing Guidelines

### Write Tests

New features should include tests:

```python
import pytest
from physlint import evaluate_video

class TestMyFeature:
    def test_new_behavior(self):
        """Test description."""
        result = evaluate_video(...)
        assert result.score > 0
```

### Test Coverage

Aim for >80% code coverage:

```bash
pytest --cov=physlint --cov-report=term-missing
```

## Documentation

### Docstring Format

Use Google-style docstrings:

```python
def my_function(param1: str, param2: int) -> bool:
    """Brief description of function.
    
    Longer description of what the function does and any important details.
    
    Args:
        param1: Description of param1.
        param2: Description of param2.
        
    Returns:
        Description of return value.
        
    Raises:
        ValueError: If param2 is negative.
        
    Example:
        ```python
        result = my_function("test", 42)
        ```
    """
```

### Update README

If adding a user-facing feature, update [README.md](README.md) with:

- Description of the feature
- Usage example
- Any new CLI commands or parameters

## Commit Message Guidelines

- Use clear, descriptive messages in present tense ("Add feature" not "Added feature")
- Reference issues where applicable (#123)
- Keep first line under 72 characters
- Add detailed description in body if needed

Examples:

```
Add --log-level CLI parameter for debugging

Previously, users couldn't control logging verbosity. This adds
a new --log-level parameter supporting DEBUG, INFO, WARNING, ERROR.

Fixes #456
```

## Release Process

Version bumping and releases are handled by maintainers. Follow [Semantic Versioning](https://semver.org/):

- **MAJOR**: Breaking API changes
- **MINOR**: New backwards-compatible features
- **PATCH**: Bug fixes and patches

## Questions or Issues?

- Check existing [GitHub Issues](https://github.com/example/physlint/issues)
- Open a new issue with clear description
- Join our Slack community (link)
- Email: support@physlint.dev

## Code Review Process

- Maintainers will review PRs for:
  - Code quality and style
  - Test coverage
  - Documentation completeness
  - Performance implications
  - Security concerns
- Address feedback in follow-up commits
- Maintainers will merge when satisfied

## License

By contributing to PhysLint, you agree that your contributions will be licensed under its MIT License.

Thank you for contributing! 🙏
