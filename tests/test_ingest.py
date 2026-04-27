from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest import mock

from physlint.ingest import IngestedVideo, download_manifest


class IngestTests(unittest.TestCase):
    def test_manifest_downloads_http_file(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest_path = Path(temp_dir) / "videos.json"
            manifest_path.write_text(
                """
                {
                  "videos": [
                    {
                      "source": "http",
                      "url": "https://example.com/sample.mp4",
                      "file_name": "sample.mp4"
                    }
                  ]
                }
                """,
                encoding="utf-8",
            )

            with mock.patch("physlint.ingest._download_http_file") as download_mock:
                download_mock.return_value = Path(temp_dir) / "sample.mp4"
                ingested = download_manifest(manifest_path, output_dir=Path(temp_dir) / "out")

        self.assertEqual(len(ingested), 1)
        self.assertIsInstance(ingested[0], IngestedVideo)
        download_mock.assert_called_once()


if __name__ == "__main__":
    unittest.main()