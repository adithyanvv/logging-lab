"""Polymorphic fuel and dining services plus aggregate counters."""
from typing import Protocol

from common import FuelType, PassengerType


class Refuelable(Protocol):
    def accepts(self, fuel_type): ...
    def refuel(self, car): ...


class Dineable(Protocol):
    def accepts(self, passengers): ...
    def serve_dinner(self, car): ...


class Stats:
    def __init__(self, seed=None, total=0, rejected=0):
        self.seed, self.total, self.rejected = seed, total, rejected
        self.served = self.unserved = 0
        self.electric = self.gas = self.people = self.robots = 0
        self.dining = self.not_dining = 0
        self.dining_people = self.dining_robots = 0
        self.electric_consumption = self.gas_consumption = 0

    def record_served(self, car):
        self.served += 1
        if car.fuel_type is FuelType.ELECTRIC:
            self.electric += 1; self.electric_consumption += car.consumption
        else:
            self.gas += 1; self.gas_consumption += car.consumption
        if car.passengers is PassengerType.PEOPLE: self.people += 1
        else: self.robots += 1
        if car.is_dining:
            self.dining += 1
            if car.passengers is PassengerType.PEOPLE: self.dining_people += 1
            else: self.dining_robots += 1
        else:
            self.not_dining += 1

    def to_dict(self):
        return {
            "SEED": self.seed, "TOTAL": self.total, "REJECTED": self.rejected,
            "ELECTRIC": self.electric, "GAS": self.gas,
            "PEOPLE": self.people, "ROBOTS": self.robots,
            "DINING": self.dining, "NOT_DINING": self.not_dining,
            "DINING_BY": {"PEOPLE": self.dining_people, "ROBOTS": self.dining_robots},
            "CONSUMPTION": {"ELECTRIC": self.electric_consumption, "GAS": self.gas_consumption},
            "SERVED": self.served, "UNSERVED": self.unserved,
        }


class ElectricStation:
    def __init__(self, stats, logger): self.stats, self.logger = stats, logger
    def accepts(self, fuel_type): return fuel_type is FuelType.ELECTRIC
    def refuel(self, car): self.logger.info(f"Refueling electric car {car.car_id}")


class GasStation:
    def __init__(self, stats, logger): self.stats, self.logger = stats, logger
    def accepts(self, fuel_type): return fuel_type is FuelType.GAS
    def refuel(self, car): self.logger.info(f"Refueling gas car {car.car_id}")


class PeopleDinner:
    def __init__(self, stats, logger): self.stats, self.logger = stats, logger
    def accepts(self, passengers): return passengers is PassengerType.PEOPLE
    def serve_dinner(self, car): self.logger.info(f"Serving dinner to people in car {car.car_id}")


class RobotDinner:
    def __init__(self, stats, logger): self.stats, self.logger = stats, logger
    def accepts(self, passengers): return passengers is PassengerType.ROBOTS
    def serve_dinner(self, car): self.logger.info(f"Serving dinner to robots in car {car.car_id}")


class NoDining:
    """Null Object: accepts all cars and safely does nothing."""
    def accepts(self, passengers): return True
    def serve_dinner(self, car): return None
