"""Send completed log lines to the console."""


class ConsoleSink:
    def write(self, line):
        """Print one already-formatted log line."""
        print(line)


if __name__ == "__main__":
    sink = ConsoleSink()
    sink.write("This line is printed by ConsoleSink.")
