"""Task 3: validate parentheses and report the steps with the Logger."""
from task1_logger import Logger, LogLevel


class ParenthesesValidator:
    def __init__(self, logger=None):
        if logger is None:
            logger = Logger("Parentheses")
        self.logger = logger

    def is_valid(self, text):
        open_count = 0
        valid = True
        reason = ""

        for position, character in enumerate(text):
            if character == "(":
                open_count += 1
                self.logger.trace(
                    f"Found an opening parenthesis at position {position}."
                )
            elif character == ")":
                if open_count == 0:
                    self.logger.warn(
                        "Found a closing parenthesis with no opening match."
                    )
                    valid = False
                    reason = "a closing parenthesis has no opening match"
                    break

                open_count -= 1
                self.logger.info("Found a matching pair.")

        if valid and open_count > 0:
            valid = False
            reason = "one or more opening parentheses have no closing match"

        result_text = "valid" if valid else "invalid"
        self.logger.info(f"Validation result: {result_text} for {text!r}.")

        if not valid:
            self.logger.error(f"Invalid string {text!r}: {reason}.")

        return valid


if __name__ == "__main__":
    # TRACE shows opening parentheses. Change this to INFO to hide TRACE messages.
    Logger.set_level(LogLevel.TRACE)
    Logger.set_format("[%t] [%l] %n: %m")

    validator = ParenthesesValidator(Logger("Parentheses"))
    examples = ["()", ")((()))", "(", "(())((()())())"]

    for text in examples:
        print(f"\nChecking {text!r}")
        validator.is_valid(text)
