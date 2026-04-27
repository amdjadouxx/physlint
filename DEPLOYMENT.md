# PhysLint Deployment Guide

This document covers production deployment of PhysLint.

## Prerequisites

- Python 3.11+
- FFmpeg (required by imageio-ffmpeg for video processing)
- 500MB+ disk space for video caches

## Installation

### From Source (Production)

```bash
# Clone repository
git clone https://github.com/example/physlint.git
cd physlint

# Create Python virtual environment
python3.11 -m venv venv
source venv/bin/activate  # on Windows: venv\Scripts\activate

# Install with pinned dependencies
pip install -r requirements-lock.txt

# Verify installation
physlint doctor
```

### From PyPI (Future)

```bash
pip install physlint==0.2.0
```

## Configuration

### Environment Variables

```bash
# Set logging level (DEBUG, INFO, WARNING, ERROR)
export PHYSLINT_LOG_LEVEL=INFO

# Set checkpoint path (default: .physlint/physics_backend.npz)
export PHYSLINT_CHECKPOINT_PATH=/path/to/checkpoint.npz

# Set temporary directory for video processing
export PHYSLINT_TMPDIR=/var/tmp/physlint

# Disable Gradio analytics (UI)
export GRADIO_ANALYTICS_ENABLED=False
```

### Checkpoint Management

PhysLint models are stored as `.npz` (NumPy compressed) files. For production:

1. **Version your checkpoints**: `physics_backend_v1.0.npz`, `physics_backend_v1.1.npz`
2. **Store in dedicated directory**: `/opt/physlint/checkpoints/`
3. **Backup regularly**: Include in daily snapshots
4. **Sign checkpoints** (future): Use cryptographic signatures to prevent tampering

Example directory structure:

```
/opt/physlint/
├── checkpoints/
│   ├── physics_backend_v1.0.npz
│   ├── physics_backend_v1.1.npz
│   └── physics_backend_latest.npz -> physics_backend_v1.1.npz
├── logs/
│   └── physlint.log
└── data/
    └── raw/
        ├── youtube/
        └── dataset/
```

## Deployment Methods

### 1. Docker Container (Recommended)

```bash
# Build image
docker build -t physlint:0.2.0 .

# Run CLI
docker run --rm -v /data:/data physlint:0.2.0 \
    evaluate --video /data/test.mp4 --checkpoint /data/model.npz

# Run web UI
docker run -p 7860:7860 physlint:0.2.0 \
    ui --host 0.0.0.0 --checkpoint /data/model.npz
```

### 2. Systemd Service (Linux)

Create `/etc/systemd/system/physlint-ui.service`:

```ini
[Unit]
Description=PhysLint Web UI
After=network.target

[Service]
Type=simple
User=physlint
WorkingDirectory=/opt/physlint
Environment="PHYSLINT_LOG_LEVEL=INFO"
ExecStart=/opt/physlint/venv/bin/physlint ui \
    --host 0.0.0.0 --port 7860 \
    --checkpoint /opt/physlint/checkpoints/physics_backend_latest.npz
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:

```bash
sudo systemctl daemon-reload
sudo systemctl enable physlint-ui
sudo systemctl start physlint-ui
sudo systemctl status physlint-ui
```

View logs:

```bash
sudo journalctl -u physlint-ui -f
```

### 3. Kubernetes Deployment

See `k8s/deployment.yaml` (future):

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: physlint
spec:
  replicas: 3
  selector:
    matchLabels:
      app: physlint
  template:
    metadata:
      labels:
        app: physlint
    spec:
      containers:
      - name: physlint
        image: physlint:0.2.0
        ports:
        - containerPort: 7860
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
```

## Health Checks

### CLI Health Check

```bash
physlint doctor --checkpoint /opt/physlint/checkpoints/physics_backend_latest.npz
```

Expected output (healthy):

```json
{
  "status": "ok",
  "message": "PhysLint scaffold is installed..."
}
```

### Web UI Health Check

```bash
curl http://localhost:7860/config
curl http://localhost:7860/info
```

### Monitoring Script

```bash
#!/bin/bash
# health_check.sh

CHECKPOINT=/opt/physlint/checkpoints/physics_backend_latest.npz

if [ ! -f "$CHECKPOINT" ]; then
  echo "CRITICAL: Checkpoint not found: $CHECKPOINT"
  exit 2
fi

if ! physlint doctor --checkpoint "$CHECKPOINT" >/dev/null 2>&1; then
  echo "CRITICAL: Doctor check failed"
  exit 2
fi

echo "OK: PhysLint is healthy"
exit 0
```

Integrate with monitoring:

```bash
# Cron job
*/5 * * * * /opt/physlint/health_check.sh || alert "PhysLint unhealthy"
```

## Performance Tuning

### Memory Usage

- **Small videos (< 60s)**: ~200MB RAM
- **Large videos (> 300s)**: ~1GB RAM

Reduce memory:

```python
# Use smaller frame_size when training
physlint train --videos ... --frame-size 8
```

### GPU Acceleration (Future)

When implemented, enable CUDA:

```bash
export CUDA_VISIBLE_DEVICES=0
export TORCH_HOME=/opt/physlint/torch_cache
```

### Batch Processing

For large-scale evaluation, use `scripts/generate_report.py`:

```bash
python scripts/generate_report.py
```

Or implement a queue:

```bash
# Using Redis + workers
redis-server &
python scripts/worker.py &
physlint queue --videos-dir /data/videos --checkpoint /model.npz
```

## Logging and Monitoring

### Log Configuration

```bash
# Set debug logging for development
physlint --log-level DEBUG evaluate --video test.mp4

# Set warning level for production
physlint --log-level WARNING evaluate --video test.mp4
```

### Log Aggregation (ELK Stack)

Configure Filebeat to ship logs:

```yaml
# filebeat.yml
filebeat.inputs:
- type: log
  enabled: true
  paths:
    - /var/log/physlint/*.log

output.elasticsearch:
  hosts: ["elasticsearch:9200"]
```

## Troubleshooting

### Issue: "No supported JavaScript runtime could be found"

This is a yt-dlp warning (non-critical). To fix:

```bash
# Install Node.js
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt-get install -y nodejs

# Or specify deno
physlint collect --youtube <url> --js-runtimes deno
```

### Issue: Video decode error

```bash
# Update FFmpeg
sudo apt-get install --only-upgrade ffmpeg

# Test video
ffmpeg -i test.mp4 -f null -
```

### Issue: Out of memory

```bash
# Use smaller frame size
physlint train --videos ... --frame-size 8 --latent-dim 8
```

### Issue: Checkpoint corruption

```bash
# Verify checkpoint
python -c "import numpy as np; np.load('checkpoint.npz')"

# Fallback to backup
cp checkpoints/physics_backend_v1.0.npz checkpoints/physics_backend_latest.npz
```

## Rollback Procedure

1. **Identify issue**: Check logs for errors
2. **Locate previous checkpoint**: `ls -lt checkpoints/`
3. **Revert symlink**: `ln -sf physics_backend_v1.0.npz physics_backend_latest.npz`
4. **Restart service**: `systemctl restart physlint-ui`
5. **Verify**: `curl http://localhost:7860/config`

## Security

- Run PhysLint under a dedicated system user (not root)
- Restrict checkpoint file permissions: `chmod 600 *.npz`
- Store credentials (if any) in environment variables or secrets vault
- Use HTTPS for web UI in production: `nginx` + `certbot`
- Keep dependencies updated: `pip list --outdated`

## Backup and Recovery

### Daily Backup

```bash
#!/bin/bash
# backup.sh
BACKUP_DIR=/backup/physlint
DATE=$(date +%Y%m%d)

mkdir -p $BACKUP_DIR
cp -r /opt/physlint/checkpoints $BACKUP_DIR/$DATE/
tar czf $BACKUP_DIR/physlint_$DATE.tar.gz $BACKUP_DIR/$DATE/
rm -rf $BACKUP_DIR/$DATE/

# Keep 30 days
find $BACKUP_DIR -name "physlint_*.tar.gz" -mtime +30 -delete
```

Schedule:

```bash
# Cron job (daily at 2 AM)
0 2 * * * /opt/physlint/backup.sh
```

## Support and Escalation

- **GitHub Issues**: https://github.com/example/physlint/issues
- **Email**: support@physlint.dev
- **Slack Community**: (future)
- **On-call**: Page on-call engineer if production down
