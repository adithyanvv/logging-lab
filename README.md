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
