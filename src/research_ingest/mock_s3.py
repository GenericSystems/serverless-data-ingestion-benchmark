from dataclasses import dataclass
from pathlib import Path
import shutil

@dataclass(frozen=True)
class S3Object:
    bucket: str
    key: str
    local_path: Path

class MockS3Client:
    """Small local S3-like adapter used by tests and local runs."""
    def __init__(self, bucket: str, root: Path):
        self.bucket = bucket
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)
    def put_text(self, key: str, body: str) -> S3Object:
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        return S3Object(self.bucket, key, path)
    def get_text(self, key: str) -> str:
        return (self.root / key).read_text(encoding="utf-8")
    def put_file(self, key: str, source_path: Path) -> S3Object:
        path = self.root / key
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source_path, path)
        return S3Object(self.bucket, key, path)
    def exists(self, key: str) -> bool:
        return (self.root / key).exists()
    def uri(self, key: str) -> str:
        return f"s3://{self.bucket}/{key}"
