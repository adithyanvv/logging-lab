"""A shop manager keeps references to displays and helps compare them."""


class DisplayManager:
    def __init__(self, name, logger=None):
        self.name = name
        self.assigned_displays = []
        self.logger = logger
        if self.logger is not None:
            self.logger.trace(f"Manager {self.name} created")

    def assign_display(self, display):
        """Keep a reference to a display assigned to this manager."""
        self.assigned_displays.append(display)
        if self.logger is not None:
            self.logger.trace(f"{display.model} assigned to {self.name}")

    def assist(self):
        """Compare each display with the next one in the manager's list."""
        comparisons = []
        for index in range(len(self.assigned_displays) - 1):
            current = self.assigned_displays[index]
            following = self.assigned_displays[index + 1]
            comparisons.append(current.compare_with_monitor(following))
        return comparisons

    def buy_display(self, display):
        """Remove and return an assigned display, or return None if absent."""
        try:
            index = self.assigned_displays.index(display)
        except ValueError:
            if self.logger is not None:
                self.logger.error(
                    f"{display.model} is not assigned to {self.name}"
                )
            return None
        bought = self.assigned_displays.pop(index)
        if self.logger is not None:
            self.logger.info(f"{self.name} bought {bought.model}")
            if not self.assigned_displays:
                self.logger.warn(f"{self.name} has no displays left")
        return bought


if __name__ == "__main__":
    from display import Display
    from console_sink import ConsoleSink
    from formatter import Formatter
    from task1_logger import Logger, LogLevel

    Logger.set_level(LogLevel.TRACE)
    shared_formatter = Formatter("[%t] [%l] %n: %m")
    shared_sink = ConsoleSink()

    first = Display(
        "Samsung-Odyssey-G5", 2560, 1440, 93,
        Logger("Display", shared_formatter, shared_sink),
    )
    second = Display(
        "LG-27GP850", 2560, 1440, 109,
        Logger("Display", shared_formatter, shared_sink),
    )
    third = Display(
        "Dell-U2723QE", 3840, 2160, 163,
        Logger("Display", shared_formatter, shared_sink),
    )

    manager_bob = DisplayManager(
        "Bob", Logger("Manager", shared_formatter, shared_sink)
    )
    manager_alice = DisplayManager(
        "Alice", Logger("Manager", shared_formatter, shared_sink)
    )

    manager_bob.assign_display(first)
    manager_bob.assign_display(second)
    manager_alice.assign_display(first)
    manager_alice.assign_display(third)

    print(f"{manager_bob.name} compares:")
    for comparison in manager_bob.assist():
        print(comparison)

    bought = manager_bob.buy_display(first)
    if bought is not None:
        print(f"{manager_bob.name} bought {bought.model}.")
    manager_bob.buy_display(second)

    # Alice still has the same Display object: removing Bob's list reference
    # does not remove Alice's reference.
    print(f"{manager_alice.name} still has:")
    for display in manager_alice.assigned_displays:
        print(f"- {display.model}")
