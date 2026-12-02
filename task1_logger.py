"""Task 1: a Logger with levels and a configurable message format."""
from datetime import datetime
from enum import IntEnum
import random
import re


class LogLevel(IntEnum):
    TRACE = 10
    INFO = 20
    WARN = 30
    ERROR = 40


class Logger:
    # These settings are shared by every Logger object.
    level = LogLevel.INFO
    format = "[%t] [%l] %n: %m"

    random_messages = {
        LogLevel.TRACE: ["Checking a program step", "Reading the next value"],
        LogLevel.INFO: ["Operation completed", "Everything looks good"],
        LogLevel.WARN: ["Please check this", "Something unexpected happened"],
        LogLevel.ERROR: ["The operation failed", "The input is invalid"],
    }

    def __init__(self, name):
        # Each Logger object has its own name.
        self.name = name

    @classmethod
    def set_level(cls, new_level):
        cls.level = new_level

    @classmethod
    def set_format(cls, new_format):
        cls.format = new_format

    def log(self, message_level, message):
        # Print only messages at or above the configured minimum level.
        if message_level < Logger.level:
            return

        values = {
            "%t": datetime.now().strftime("%H:%M:%S"),
            "%m": message,
            "%n": self.name,
            "%l": message_level.name,
        }

        # Extra credit: %r selects a random phrase for this message's level.
        if "%r" in Logger.format:
            values["%r"] = random.choice(Logger.random_messages[message_level])

        # Replace placeholders in the format string, leaving other text alone.
        output = re.sub(r"%[tmlnr]", lambda match: values[match.group(0)], Logger.format)
        print(output)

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

    # Change the shared format and show the extra-credit random placeholder.
    Logger.set_format("%l - %n - %m (%r)")
    logger.info("The program finished.")
