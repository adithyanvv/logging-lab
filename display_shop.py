"""Run Display Shop commands read from a text file."""

import shlex
import sys

from console_sink import ConsoleSink
from display import Display
from display_manager import DisplayManager
from formatter import Formatter
from task1_logger import LogLevel, Logger


class DisplayShop:
    """Store displays and managers and execute simple shop commands."""

    def __init__(self):
        Logger.set_level(LogLevel.TRACE)
        formatter = Formatter("[%t] [%l] %n: %m")
        sink = ConsoleSink()
        self.formatter = formatter
        self.sink = sink
        self.displays = {}
        self.managers = {}
        self.shop_logger = Logger("Shop", formatter, sink)

    def _logger(self, name):
        return Logger(name, self.formatter, self.sink)

    def _require_count(self, words, expected, line_number):
        if len(words) != expected:
            raise ValueError(
                f"line {line_number}: {words[0]} expects "
                f"{expected - 1} argument(s), got {len(words) - 1}"
            )

    def execute(self, words, line_number):
        """Execute one parsed command, logging malformed or invalid input."""
        if not words:
            return

        command = words[0].upper()
        try:
            if command == "MANAGER":
                self._require_count(words, 2, line_number)
                name = words[1]
                if name in self.managers:
                    raise ValueError(f"line {line_number}: manager '{name}' already exists")
                self.managers[name] = DisplayManager(name, self._logger("Manager"))
                print(f"Added manager {name}.")

            elif command == "DISPLAY":
                self._require_count(words, 5, line_number)
                model = words[1]
                if model in self.displays:
                    raise ValueError(f"line {line_number}: display '{model}' already exists")
                try:
                    width, height, ppi = map(int, words[2:5])
                except ValueError as exc:
                    raise ValueError(
                        f"line {line_number}: width, height, and ppi must be whole numbers"
                    ) from exc
                if width <= 0 or height <= 0 or ppi <= 0:
                    raise ValueError(f"line {line_number}: display measurements must be positive")
                self.displays[model] = Display(
                    model, width, height, ppi, self._logger("Display")
                )
                print(f"Added display {model}.")

            elif command == "ASSIGN":
                self._require_count(words, 3, line_number)
                manager = self._get_manager(words[1], line_number)
                display = self._get_display(words[2], line_number)
                manager.assign_display(display)

            elif command == "COMPARE":
                self._require_count(words, 2, line_number)
                manager = self._get_manager(words[1], line_number)
                comparisons = manager.assist()
                if not comparisons:
                    self._logger("Manager").warn(
                        f"{manager.name} needs at least two assigned displays to compare"
                    )
                for comparison in comparisons:
                    print(comparison)

            elif command == "BUY":
                self._require_count(words, 3, line_number)
                manager = self._get_manager(words[1], line_number)
                display = self._get_display(words[2], line_number)
                bought = manager.buy_display(display)
                if bought is not None:
                    print(f"{manager.name} bought {bought.model}.")

            elif command == "LIST":
                self._require_count(words, 2, line_number)
                manager = self._get_manager(words[1], line_number)
                print(f"{manager.name}'s displays:")
                if not manager.assigned_displays:
                    print("- none")
                else:
                    for display in manager.assigned_displays:
                        print(f"- {display.model}")

            else:
                raise ValueError(
                    f"line {line_number}: unknown command '{words[0]}'"
                )
        except ValueError as exc:
            self.shop_logger.error(str(exc))

    def _get_manager(self, name, line_number):
        try:
            return self.managers[name]
        except KeyError as exc:
            raise ValueError(f"line {line_number}: manager '{name}' does not exist") from exc

    def _get_display(self, model, line_number):
        try:
            return self.displays[model]
        except KeyError as exc:
            raise ValueError(f"line {line_number}: display '{model}' does not exist") from exc

    def run_file(self, path):
        """Read and execute commands in order, ignoring blank and comment lines."""
        try:
            with open(path, "r", encoding="utf-8") as command_file:
                for line_number, line in enumerate(command_file, start=1):
                    try:
                        words = shlex.split(line, comments=True)
                    except ValueError as exc:
                        self.shop_logger.error(f"line {line_number}: {exc}")
                        continue
                    self.execute(words, line_number)
        except OSError as exc:
            self.shop_logger.error(f"cannot read command file '{path}': {exc}")
            return 1
        return 0


if __name__ == "__main__":
    command_path = sys.argv[1] if len(sys.argv) > 1 else "commands.txt"
    if len(sys.argv) > 2:
        print("Usage: python3 display_shop.py [commands.txt]")
        raise SystemExit(2)
    raise SystemExit(DisplayShop().run_file(command_path))
