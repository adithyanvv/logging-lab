"""Car domain model and polymorphic readers for line and JSON inputs."""
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from common import FuelType, InvalidCarException, PassengerType


@dataclass(frozen=True)
class Car:
    car_id: int
    fuel_type: FuelType
    passengers: PassengerType
    is_dining: bool
    consumption: int

    @property
    def wants_dinner(self):
        return self.is_dining


class CarReader(Protocol):
    def read(self, path, logger): ...


class LinesCarReader:
    """Parse one `id fuel passengers dining consumption` record per line."""
    def read(self, path, logger):
        cars, total, rejected = [], 0, 0
        try:
            source = Path(path).open(encoding="utf-8")
        except OSError as exc:
            logger.error(f"cannot read cars file {path}: {exc.strerror}")
            return cars, total, rejected, False
        with source:
            for line_number, raw in enumerate(source, 1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                total += 1
                try:
                    car = self._parse(line)
                except InvalidCarException as exc:
                    rejected += 1
                    logger.error(str(exc))
                    continue
                logger.trace(f"Read car {car.car_id}")
                cars.append(car)
        return cars, total, rejected, True

    @staticmethod
    def _parse(line):
        words = line.split()
        if len(words) != 5:
            label = words[0] if words else "?"
            raise InvalidCarException(f"car {label}: expected 5 fields, got {len(words)}")
        car_id = words[0]
        try:
            number = int(car_id)
        except ValueError as exc:
            raise InvalidCarException(f"car {car_id}: id must be an integer") from exc
        try:
            fuel = FuelType(words[1].upper())
        except ValueError as exc:
            raise InvalidCarException(f"car {number}: unknown type {words[1]}") from exc
        try:
            passenger = PassengerType(words[2].upper())
        except ValueError as exc:
            raise InvalidCarException(f"car {number}: invalid passengers {words[2]}") from exc
        if words[3].lower() not in ("true", "false"):
            raise InvalidCarException(f"car {number}: isDining must be true or false")
        try:
            consumption = int(words[4])
        except ValueError as exc:
            raise InvalidCarException(f"car {number}: consumption must be an integer") from exc
        if consumption < 0:
            raise InvalidCarException(f"car {number}: consumption cannot be negative")
        return Car(number, fuel, passenger, words[3].lower() == "true", consumption)


class JsonCarReader:
    """Read a JSON array or newline-separated JSON objects."""
    def read(self, path, logger):
        cars, total, rejected = [], 0, 0
        try:
            text = Path(path).read_text(encoding="utf-8")
        except OSError as exc:
            logger.error(f"cannot read cars file {path}: {exc.strerror}")
            return cars, total, rejected, False
        try:
            data = json.loads(text)
            records = data if isinstance(data, list) else [data]
        except json.JSONDecodeError:
            records = []
            for line in text.splitlines():
                if line.strip():
                    try:
                        records.append(json.loads(line))
                    except json.JSONDecodeError as exc:
                        records.append(exc)
        for row, record in enumerate(records, 1):
            total += 1
            try:
                if isinstance(record, Exception):
                    raise InvalidCarException(f"record {row}: invalid JSON ({record.msg})")
                if not isinstance(record, dict):
                    raise InvalidCarException(f"record {row}: expected a JSON object")
                fields = ("id", "type", "passengers", "isDining", "consumption")
                missing = [field for field in fields if field not in record]
                if missing:
                    raise InvalidCarException(f"record {row}: missing field {missing[0]}")
                dining = record["isDining"]
                if not isinstance(dining, bool):
                    raise InvalidCarException(f"record {row}: isDining must be boolean")
                car = LinesCarReader._parse(
                    f"{record['id']} {record['type']} {record['passengers']} {str(dining).lower()} {record['consumption']}"
                )
            except (InvalidCarException, TypeError, ValueError) as exc:
                rejected += 1
                logger.error(str(exc))
                continue
            logger.trace(f"Read car {car.car_id}")
            cars.append(car)
        return cars, total, rejected, True
