"""Command-line entry point for the configurable Car Station application."""
import json
import sys
from pathlib import Path

from cars import JsonCarReader, LinesCarReader
from common import ConfigException, NoStationException
from config import Config
from dispatcher import Dispatcher
from logger import LoggerFactory
from services import Stats
from station import StationFactory


def run(config_path):
    config = Config.load(config_path)
    base = config.path.parent
    loggers = LoggerFactory(config, base)
    app_logger = loggers.create("StationApp")
    serve_every_text = config.get("serve.every")
    if serve_every_text is None:
        app_logger.warn("serve.every is missing; using default '5'")
        serve_every_text = "5"
    try:
        serve_every = int(serve_every_text)
        if serve_every <= 0: raise ValueError
    except ValueError as exc:
        raise ConfigException("serve.every must be a positive integer") from exc
    seed_text = config.get("seed")
    try:
        seed = int(seed_text) if seed_text is not None else None
    except ValueError as exc:
        raise ConfigException("seed must be an integer") from exc
    stats = Stats(seed)
    station_factory = StationFactory(stats, loggers)
    stations = []
    for key, definition in config.values.items():
        if not key.startswith("station."):
            continue
        name = key[len("station."):]
        try:
            stations.append(station_factory.create(name, definition))
        except ConfigException as exc:
            app_logger.error(str(exc))
    if not stations:
        raise ConfigException("configuration did not define any valid stations")
    input_name = config.get("input")
    if input_name is None:
        app_logger.warn("input is missing; using default 'cars.txt'")
        input_name = "cars.txt"
    input_path = Path(input_name)
    if not input_path.is_absolute(): input_path = base / input_path
    if seed is None:
        expected_path = base / "stats.json"
        try:
            seed = json.loads(expected_path.read_text(encoding="utf-8")).get("SEED")
            stats.seed = seed
        except (OSError, ValueError, AttributeError):
            pass
    reader = JsonCarReader() if input_path.suffix.lower() == ".json" else LinesCarReader()
    cars, total, rejected, opened = reader.read(input_path, loggers.create("CarReader"))
    stats.total, stats.rejected = total, rejected
    if not opened:
        return 1
    dispatcher = Dispatcher(stations, serve_every, loggers.create("Dispatcher"), stats)
    for car in cars:
        try:
            station_name = dispatcher.dispatch(car)
            app_logger.trace(f"Car {car.car_id} dispatched to {station_name}")
        except NoStationException as exc:
            app_logger.error(str(exc))
            stats.unserved += 1
    dispatcher.finish()
    result = stats.to_dict()
    expected_path = base / config.get_or("expected.stats", "stats.json")
    try:
        expected = json.loads(expected_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        expected = None
    if expected is not None:
        keys = ("TOTAL", "REJECTED", "ELECTRIC", "GAS", "PEOPLE", "ROBOTS",
                "DINING", "NOT_DINING", "DINING_BY", "CONSUMPTION")
        differences = {key: {"expected": expected.get(key), "actual": result.get(key)}
                       for key in keys if expected.get(key) != result.get(key)}
        if differences:
            app_logger.warn("Statistics differ from stats.json: " + json.dumps(differences, sort_keys=True))
        else:
            app_logger.info("Statistics match stats.json")
    app_logger.info("Final stats: " + json.dumps(result, sort_keys=True))
    print(json.dumps(result, indent=2))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if len(argv) != 1:
        print("Usage: python3 station_main.py <config-file>", file=sys.stderr)
        return 2
    try:
        return run(argv[0])
    except ConfigException as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Input/output error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
