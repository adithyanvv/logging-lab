"""Format log events as text without sending them to an output destination."""

from datetime import datetime
import random
import re


class Formatter:
    """Turn a level, logger name, and message into one formatted line."""

    random_messages = {
        "TRACE": ["Checking a program step", "Reading the next value"],
        "INFO": ["Operation completed", "Everything looks good"],
        "WARN": ["Please check this", "Something unexpected happened"],
        "ERROR": ["The operation failed", "The input is invalid"],
    }

    def __init__(self, format_string="[%t] [%l] %n: %m"):
        # Each Formatter object can have its own format. Passing the same
        # Formatter object to multiple loggers lets those loggers share it.
        self.format_string = format_string

    def format(self, logger_name, level, message):
        """Return a line with %t, %l, %n, %m, and the optional %r replaced."""
        level_name = getattr(level, "name", str(level))
        values = {
            "%t": datetime.now().strftime("%H:%M:%S"),
            "%l": level_name,
            "%n": str(logger_name),
            "%m": str(message),
            "%r": random.choice(self.random_messages.get(level_name, [""])),
        }

        # Substitute only in the format template. Text inserted for %m is not
        # processed again, so a message containing the characters "%n" keeps
        # them literally instead of replacing them with the logger's name.
        return re.sub(
            r"%[tlmnr]",
            lambda match: values[match.group(0)],
            self.format_string,
        )


if __name__ == "__main__":
    from task1_logger import LogLevel

    default_formatter = Formatter()
    short_formatter = Formatter("%l >> %n: %m")

    print(default_formatter.format("Demo", LogLevel.INFO, "Program started"))
    print(short_formatter.format("Demo", LogLevel.WARN, "Check this value"))
    print(default_formatter.format("Demo", LogLevel.INFO, "Ratio is 100%n"))
