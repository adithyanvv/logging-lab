"""Composable logging interfaces, implementations, and config factory."""
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Protocol

from common import ConfigException, LogLevel


class Sink(Protocol):
    def write(self, line: str) -> None: ...


class Formatter(Protocol):
    def format(self, level: LogLevel, name: str, message: str) -> str: ...


class ConsoleSink:
    def write(self, line):
        print(line)


class FileSink:
    def __init__(self, path):
        self.path = Path(path)

    def write(self, line):
        with self.path.open("a", encoding="utf-8") as f:
            f.write(line + "\n")


class MultiSink:
    def __init__(self, sinks):
        self.sinks = list(sinks)

    def write(self, line):
        for sink in self.sinks:
            sink.write(line)


class PatternFormatter:
    def __init__(self, pattern="[%t] [%l] %n: %m"):
        self.pattern = pattern

    def format(self, level, name, message):
        values = {"%t": datetime.now().strftime("%H:%M:%S"), "%l": level.name,
                  "%n": name, "%m": str(message)}
        return re.sub(r"%[tlmn]", lambda match: values[match.group(0)], self.pattern)


class JsonFormatter:
    def format(self, level, name, message):
        return json.dumps({"time": datetime.now().strftime("%H:%M:%S"),
                           "level": level.name, "logger": name,
                           "message": str(message)}, ensure_ascii=False)


class Logger:
    def __init__(self, name, formatter, sink, level=LogLevel.INFO):
        self.name, self.formatter, self.sink, self.level = name, formatter, sink, level

    def log(self, level, message):
        if level.value >= self.level.value:
            self.sink.write(self.formatter.format(level, self.name, message))

    def trace(self, message): self.log(LogLevel.TRACE, message)
    def info(self, message): self.log(LogLevel.INFO, message)
    def warn(self, message): self.log(LogLevel.WARN, message)
    def error(self, message): self.log(LogLevel.ERROR, message)


class LoggerFactory:
    def __init__(self, config, base_dir="."):
        self.config, self.base_dir = config, Path(base_dir)
        bootstrap = Logger("LoggerFactory", PatternFormatter(), ConsoleSink(), LogLevel.WARN)

        def setting(key, default):
            value = config.get(key)
            if value is None:
                bootstrap.warn(f"{key} is missing; using default {default!r}")
                return default
            return value

        self.level = LogLevel.parse(setting("log.level", "INFO"))
        fmt = setting("log.format", "pattern").strip().lower()
        if fmt == "pattern":
            self.formatter = PatternFormatter(setting("log.pattern", "[%t] [%l] %n: %m"))
        elif fmt == "json":
            self.formatter = JsonFormatter()
        else:
            raise ConfigException(f"unknown log.format {fmt!r}")
        sinks = []
        for kind in setting("log.sinks", "console").split(","):
            kind = kind.strip().lower()
            if kind == "console":
                sinks.append(ConsoleSink())
            elif kind == "file":
                path = config.get("log.file")
                if not path:
                    raise ConfigException("log.file is required when log.sinks includes file")
                sinks.append(FileSink(self.base_dir / path))
            elif kind:
                raise ConfigException(f"unknown log sink {kind!r}")
        if not sinks:
            raise ConfigException("log.sinks must name at least one sink")
        self.sink = sinks[0] if len(sinks) == 1 else MultiSink(sinks)

    def create(self, name):
        return Logger(name, self.formatter, self.sink, self.level)
