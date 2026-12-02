"""Task 2: check whether parentheses in a string are balanced and ordered."""


def is_valid(text):
    open_count = 0

    for character in text:
        if character == "(":
            open_count += 1
        elif character == ")":
            # A closing parenthesis cannot come before its opening match.
            if open_count == 0:
                return False
            open_count -= 1

    # Any opening parentheses left over do not have closing matches.
    return open_count == 0


if __name__ == "__main__":
    examples = [
        ("()", True),
        (")((()))", False),
        ("(", False),
        ("(())((()())())", True),
    ]

    for text, expected in examples:
        result = is_valid(text)
        print(f"Input: {text!r} | Expected: {expected} | Result: {result}")
