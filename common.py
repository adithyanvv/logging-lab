"""Shared types and exceptions for the Lab 3 practice implementation."""
from enum import Enum


class ConfigException(Exception):
    """Raised when application configuration is invalid."""


class InvalidCarException(Exception):
    """Raised when one input row cannot be converted into a Car."""


class QueueFullException(Exception):
    """Raised when a bounded queue has no free slots."""


class EmptyQueueException(Exception):
    """Raised when dequeue is called on an empty queue."""


class NoStationException(Exception):
    """Raised when no station can accept a car."""


class LogLevel(Enum):
    TRACE = 10
    INFO = 20
    WARN = 30
    ERROR = 40

    @classmethod
    def parse(cls, value):
        try:
            return cls[value.strip().upper()]
        except (KeyError, AttributeError) as exc:
            raise ConfigException(f"unknown log level {value!r}") from exc


class FuelType(Enum):
    ELECTRIC = "ELECTRIC"
    GAS = "GAS"


class PassengerType(Enum):
    PEOPLE = "PEOPLE"
    ROBOTS = "ROBOTS"
