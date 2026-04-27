from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence

import yt_dlp


@dataclass(frozen=True)
class IngestedVideo:
    source: str
    path: Path


def download_youtube_videos(urls: Sequence[str], output_dir: str | Path) -> list[IngestedVideo]:
    if not urls:
        raise ValueError("At least one YouTube URL is required.")

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    options = {
        "outtmpl": str(destination / "%(title).200s_%(id)s.%(ext)s"),
        "format": "mp4/bestvideo+bestaudio/best",
        "merge_output_format": "mp4",
        "quiet": True,
        "noplaylist": False,
    }

    downloaded: list[IngestedVideo] = []
    with yt_dlp.YoutubeDL(options) as downloader:
        for url in urls:
            info = downloader.extract_info(url, download=True)
            file_path = Path(downloader.prepare_filename(info))
            if file_path.suffix.lower() != ".mp4":
                mp4_candidate = file_path.with_suffix(".mp4")
                if mp4_candidate.exists():
                    file_path = mp4_candidate
            downloaded.append(IngestedVideo(source=url, path=file_path))

    return downloaded


def download_manifest(manifest_path: str | Path, output_dir: str | Path) -> list[IngestedVideo]:
    path = Path(manifest_path)
    if not path.exists():
        raise FileNotFoundError(f"Manifest not found: {path}")

    manifest = _load_manifest(path)
    videos = manifest.get("videos", [])
    if not isinstance(videos, list) or not videos:
        raise ValueError("Manifest must define a non-empty `videos` list.")

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)

    ingested: list[IngestedVideo] = []
    for item in videos:
        if not isinstance(item, dict):
            raise ValueError("Each manifest item must be an object.")
        source = str(item.get("source", "")).strip()
        url = str(item.get("url", "")).strip()
        file_name = str(item.get("file_name", "")).strip()
        if not source or not url or not file_name:
            raise ValueError("Each manifest item must include source, url, and file_name.")

        output_path = destination / file_name
        if source.lower() == "youtube":
            ingested.extend(download_youtube_videos([url], output_dir=output_path.parent))
        else:
            _download_http_file(url, output_path)
            ingested.append(IngestedVideo(source=url, path=output_path))

    return ingested


def _load_manifest(path: Path) -> dict[str, Any]:
    suffix = path.suffix.lower()
    if suffix in {".json"}:
        return json.loads(path.read_text(encoding="utf-8-sig"))

    if suffix in {".yaml", ".yml"}:
        try:
            import yaml
        except ImportError as exc:  # pragma: no cover - dependency is installed in the workspace
            raise RuntimeError("PyYAML is required to read YAML manifests.") from exc
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("YAML manifest must be a mapping.")
        return data

    raise ValueError("Manifest must be JSON or YAML.")


def _download_http_file(url: str, output_path: Path) -> Path:
    import urllib.request

    output_path.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            ),
            "Accept": "video/mp4,video/*;q=0.9,*/*;q=0.8",
        },
    )
    with urllib.request.urlopen(request) as response, output_path.open("wb") as file_handle:
        file_handle.write(response.read())
    return output_path