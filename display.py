"""Display objects compare physical screen size and sharpness."""

import math


class Display:
    def __init__(self, model, width, height, ppi, logger=None):
        self.model = model
        self.width = width
        self.height = height
        self.ppi = ppi
        self.logger = logger
        if self.logger is not None:
            self.logger.trace(f"Display {self.model} created")

    def _diagonal_inches(self):
        """Calculate physical screen diagonal from pixels and pixels per inch."""
        return math.hypot(self.width, self.height) / self.ppi

    def compare_size(self, other):
        """Describe which display has the larger physical screen."""
        this_size = self._diagonal_inches()
        other_size = other._diagonal_inches()

        if math.isclose(this_size, other_size, rel_tol=1e-9):
            return (
                f'{self.model} and {other.model} are the same size '
                f'({this_size:.1f}").'
            )

        if this_size > other_size:
            bigger, smaller = self, other
            bigger_size, smaller_size = this_size, other_size
        else:
            bigger, smaller = other, self
            bigger_size, smaller_size = other_size, this_size

        return (
            f'{bigger.model} ({bigger_size:.1f}") is bigger than '
            f'{smaller.model} ({smaller_size:.1f}").'
        )

    def compare_sharpness(self, other):
        """Describe which display has more pixels per inch."""
        if math.isclose(self.ppi, other.ppi, rel_tol=1e-9):
            return f"{self.model} and {other.model} have equal sharpness ({self.ppi:g} ppi)."

        if self.ppi > other.ppi:
            sharper, less_sharp = self, other
        else:
            sharper, less_sharp = other, self

        return (
            f"{sharper.model} ({sharper.ppi:g} ppi) is sharper than "
            f"{less_sharp.model} ({less_sharp.ppi:g} ppi)."
        )

    def compare_with_monitor(self, other):
        """Compare both measures and summarize whether one display leads overall."""
        size_result = self.compare_size(other)
        sharpness_result = self.compare_sharpness(other)

        size_difference = self._diagonal_inches() - other._diagonal_inches()
        sharpness_difference = self.ppi - other.ppi

        if math.isclose(size_difference, 0, abs_tol=1e-9) and math.isclose(
            sharpness_difference, 0, abs_tol=1e-9
        ):
            verdict = f"Final verdict: {self.model} and {other.model} are equivalent."
        elif size_difference >= 0 and sharpness_difference >= 0:
            verdict = f"Final verdict: {self.model} leads in size and sharpness."
        elif size_difference <= 0 and sharpness_difference <= 0:
            verdict = f"Final verdict: {other.model} leads in size and sharpness."
        else:
            verdict = (
                f"Final verdict: neither display leads in both measures; "
                f"compare your preference for screen size and sharpness."
            )

        return f"{size_result}\n{sharpness_result}\n{verdict}"


if __name__ == "__main__":
    from console_sink import ConsoleSink
    from formatter import Formatter
    from task1_logger import Logger, LogLevel

    Logger.set_level(LogLevel.TRACE)
    shared_formatter = Formatter("[%t] [%l] %n: %m")
    shared_sink = ConsoleSink()

    displays = [
        Display(
            "Samsung-Odyssey-G5", 2560, 1440, 93,
            Logger("Display", shared_formatter, shared_sink),
        ),
        Display(
            "LG-27GP850", 2560, 1440, 109,
            Logger("Display", shared_formatter, shared_sink),
        ),
        Display(
            "Dell-U2723QE", 3840, 2160, 163,
            Logger("Display", shared_formatter, shared_sink),
        ),
    ]

    print(displays[0].compare_with_monitor(displays[1]))
    print()
    print(displays[0].compare_with_monitor(displays[2]))
