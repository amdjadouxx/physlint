FROM python:3.13-slim

LABEL maintainer="PhysLint Contributors <info@physlint.dev>"
LABEL version="0.2.0"
LABEL description="PhysLint: Physics Plausibility Linter for AI-generated Videos"

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    git \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml README.md LICENSE* ./
COPY physlint/ ./physlint/
COPY scripts/ ./scripts/
COPY tests/ ./tests/

# Install Python dependencies
RUN pip install --no-cache-dir -e .

# Create non-root user
RUN useradd -m -u 1000 physlint && chown -R physlint:physlint /app
USER physlint

# Verify installation
RUN physlint doctor

# Expose web UI port
EXPOSE 7860

# Default command: run web UI
ENTRYPOINT ["physlint"]
CMD ["ui", "--host", "0.0.0.0"]
