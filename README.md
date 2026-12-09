# Logging and Display Shop Lab

Python files for the Logger, Parentheses Validator, and Display Shop tasks.

## Files

- `task1_logger.py` implements the Logger and log levels.
- `task2_parentheses.py` checks whether parentheses are balanced.
- `task3_logged_parentheses.py` uses the Logger while validating parentheses.
- `display.py` models and compares displays.
- `display_manager.py` stores assigned displays and supports comparisons and purchases.
- `display_shop.py` reads and executes commands from a text file.
- `commands.txt` is a sample command file.

## Lab 3: Car Station

The Lab 3 implementation is in `common.py`, `logger.py`, `config.py`, `cars.py`,
`queues.py`, `services.py`, `station.py`, `dispatcher.py`, and `station_main.py`.
It uses the Lab 2 repository as its base while keeping the Lab 3 logger
configuration in `logger.py`.

Run the good or broken station configuration with:

```sh
python3 station_main.py stations-good.conf
python3 station_main.py stations-broken.conf
```

The supplied `cars.txt` is a small local sample. Replace it with the course
generator's output to compare against the accompanying `stats.json`. The app
also accepts a JSON array or newline-delimited JSON records by using a `.json`
input filename in the config.

## Run in VS Code

Open this folder in VS Code. Open `display_shop.py` and click **Run Python File** to process `commands.txt`. You can also run `python3 display_shop.py another-file.txt` from this folder.

Commands are one per line. Lines starting with `#` and blank lines are ignored. Supported commands are:

```text
MANAGER <name>
DISPLAY <model> <width_pixels> <height_pixels> <ppi>
ASSIGN <manager> <model>
COMPARE <manager>
BUY <manager> <model>
LIST <manager>
```

For example, try changing `ASSIGN Bob Samsung-Odyssey-G5` to `ASSIGN Bob Missing-Display` in `commands.txt`. The shop logs the invalid display and continues with the remaining lines.
