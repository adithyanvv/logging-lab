"""Simple key = value configuration reader."""
from pathlib import Path

from common import ConfigException


class Config:
    def __init__(self, values, path):
        self.values, self.path = values, Path(path)

    @classmethod
    def load(cls, path):
        path = Path(path)
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError as exc:
            raise ConfigException(f"cannot read config {path}: {exc.strerror}") from exc
        values = {}
        for number, raw in enumerate(lines, 1):
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            key, sep, value = line.partition("=")
            if not sep or not key.strip():
                raise ConfigException(f"{path}:{number}: expected key = value")
            values[key.strip()] = value.strip()
        return cls(values, path.resolve())

    def get(self, key):
        return self.values.get(key)

    def get_or(self, key, default):
        return self.values.get(key, default)

    def __getitem__(self, key):
        return self.values[key]
