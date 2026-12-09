"""Dispatch cars to the first compatible station with available capacity."""
from common import NoStationException, QueueFullException


class Dispatcher:
    def __init__(self, stations, serve_every, logger, stats):
        self.stations, self.serve_every = list(stations), serve_every
        self.logger, self.stats, self.dispatched = logger, stats, 0

    def dispatch(self, car):
        for station in self.stations:
            if not station.can_serve(car):
                continue
            if station.queue.is_full():
                self.logger.warn(f"Station {station.name} is full; trying next station for car {car.car_id}")
                continue
            try:
                station.add_car(car)
            except QueueFullException:
                self.logger.warn(f"Station {station.name} filled while adding car {car.car_id}; trying next station")
                continue
            self.dispatched += 1
            if self.dispatched % self.serve_every == 0:
                self.serve_waiting()
            return station.name
        raise NoStationException(f"no station can take car {car.car_id}")

    def serve_waiting(self):
        for station in self.stations:
            station.serve_cars()

    def finish(self):
        self.serve_waiting()
