"""Station composition and the one place that chooses concrete services."""
from common import ConfigException, FuelType
from queues import CircularQueue, LinkedQueue, PriorityQueue
from services import ElectricStation, GasStation, NoDining, PeopleDinner, RobotDinner


class CarStation:
    def __init__(self, name, queue, fuel_service, dining_service, stats, logger,
                 fuel_name, dining_name):
        self.name, self.queue = name, queue
        self.fuel, self.dining, self.stats, self.logger = fuel_service, dining_service, stats, logger
        self.logger.info(
            f"Built station {name}: fuel={fuel_name}, restaurant={dining_name}, "
            f"queue={type(queue).__name__}"
        )

    def can_serve(self, car):
        return self.fuel.accepts(car.fuel_type) and (
            not car.is_dining or self.dining.accepts(car.passengers)
        )

    def add_car(self, car):
        self.queue.enqueue(car)
        self.logger.trace(f"Car {car.car_id} added to station {self.name}")

    def serve_cars(self):
        count = 0
        while not self.queue.is_empty():
            car = self.queue.dequeue()
            if car.is_dining:
                self.dining.serve_dinner(car)
            self.fuel.refuel(car)
            self.stats.record_served(car)
            count += 1
        self.logger.info(f"Station {self.name} served {count} cars")
        return count


class StationFactory:
    def __init__(self, stats, logger_factory):
        self.stats, self.logger_factory = stats, logger_factory

    def create(self, name, definition):
        words = definition.split()
        if len(words) not in (3, 4):
            raise ConfigException(f"station.{name}: expected fuel restaurant queue [capacity]")
        fuel_name, dining_name, queue_name = (w.upper() for w in words[:3])
        try: fuel_type = FuelType(fuel_name)
        except ValueError as exc: raise ConfigException(f"station.{name}: unknown fuel {fuel_name}") from exc
        if dining_name == "PEOPLE": dining = PeopleDinner(self.stats, self.logger_factory.create("Dining"))
        elif dining_name == "ROBOTS": dining = RobotDinner(self.stats, self.logger_factory.create("Dining"))
        elif dining_name == "NONE": dining = NoDining()
        else: raise ConfigException(f"station.{name}: unknown restaurant {dining_name}")
        if queue_name == "CIRCULAR":
            if len(words) != 4: raise ConfigException(f"station.{name}: circular queue requires a capacity")
            try: queue = CircularQueue(int(words[3]))
            except (ValueError, TypeError) as exc: raise ConfigException(f"station.{name}: invalid queue capacity") from exc
        elif queue_name == "LINKED":
            if len(words) != 3: raise ConfigException(f"station.{name}: linked queue takes no capacity")
            queue = LinkedQueue()
        elif queue_name == "PRIORITY":
            if len(words) != 3: raise ConfigException(f"station.{name}: priority queue takes no capacity")
            queue = PriorityQueue()
        else: raise ConfigException(f"station.{name}: unknown queue type {queue_name}")
        fuel = ElectricStation(self.stats, self.logger_factory.create("Fuel")) if fuel_type is FuelType.ELECTRIC else GasStation(self.stats, self.logger_factory.create("Fuel"))
        return CarStation(name, queue, fuel, dining, self.stats,
                          self.logger_factory.create("Station"), fuel_type.name,
                          dining_name)
