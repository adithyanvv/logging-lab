"""Lab 2 Logger: filters events and sends formatted lines to a sink."""
from enum import IntEnum

from console_sink import ConsoleSink
from formatter import Formatter


class LogLevel(IntEnum):
    TRACE = 10
    INFO = 20
    WARN = 30
    ERROR = 40


class Logger:
    # The minimum level remains shared by every Logger object.
    level = LogLevel.INFO

    def __init__(self, name, formatter=None, sink=None):
        """Build default parts or use Formatter and sink objects supplied in."""
        self.name = name
        if formatter is None and sink is None:
            # Composition: this Logger creates and owns its parts.
            self.formatter = Formatter()
            self.sink = ConsoleSink()
        elif formatter is not None and sink is not None:
            # Aggregation: these objects were created elsewhere and may be shared.
            self.formatter = formatter
            self.sink = sink
        else:
            raise ValueError("Provide both formatter and sink, or neither.")

    @classmethod
    def set_level(cls, new_level):
        """Set the shared minimum logging level."""
        cls.level = new_level

    def log(self, message_level, message):
        """Filter a message, format it, and send it to the configured sink."""
        if message_level < Logger.level:
            return

        line = self.formatter.format(self.name, message_level, message)
        self.sink.write(line)

    def trace(self, message):
        self.log(LogLevel.TRACE, message)

    def info(self, message):
        self.log(LogLevel.INFO, message)

    def warn(self, message):
        self.log(LogLevel.WARN, message)

    def error(self, message):
        self.log(LogLevel.ERROR, message)


if __name__ == "__main__":
    logger = Logger("Demo")

    # INFO is the default minimum: TRACE is hidden, while INFO and above print.
    logger.trace("This detailed message is hidden at the INFO setting.")
    logger.info("The program started.")
    logger.warn("The program found something unexpected.")
    logger.error("The program found an error.")

    # Aggregation: create the formatter and sink outside the Logger, then share them.
    shared_formatter = Formatter("%l - %n - %m (%r)")
    shared_sink = ConsoleSink()
    parser_logger = Logger("Parser", shared_formatter, shared_sink)
    manager_logger = Logger("Manager", shared_formatter, shared_sink)
    parser_logger.info("The parser is ready.")
    manager_logger.info("The manager is ready.")
