import logging

# Define custom STEP level
STEP_LEVEL = 25
logging.addLevelName(STEP_LEVEL, "STEP")

# Define custom TEST RESULT level
RESULT_LEVEL = 26
logging.addLevelName(RESULT_LEVEL, "RESULT")

# Extend the Logger class to hold steps more visualized
def step(self, message, *args, **kwargs):
    box_width = max(len(message) + 4, 40)
    border = "-" * box_width
    line = f"| {message.ljust(box_width - 2)}|"
    boxed_message = f"\n{border}\n{line}\n{border}"

    # Save original formatter
    original_formatters = []
    for handler in self.handlers:
        original_formatters.append(handler.formatter)
        handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S"))

    # Log the boxed message
    self._log(STEP_LEVEL, boxed_message, args, **kwargs)

    # Restore original formatters
    for handler, original in zip(self.handlers, original_formatters):
        handler.setFormatter(original)

# Attach the method to Logger class
logging.Logger.step = step

def test_result(self, message, *args, **kwargs):
    box_width = max(len(message) + 4, 40)
    border = "-" * box_width
    padding = (box_width - 2 - len(message)) // 2   # No. of spaces needed to center the message
    line = f"|{' ' * padding}{message}{' ' * (box_width - 2 - len(message) - padding)}|"
    # line = f"| {message.ljust(box_width - 2)}|"
    boxed_message = f"\n{border}\n{line}\n{border}"

    # Save original formatter
    original_formatters = []
    for handler in self.handlers:
        original_formatters.append(handler.formatter)
        handler.setFormatter(logging.Formatter("[%(asctime)s] %(message)s", "%Y-%m-%d %H:%M:%S"))

    # Log the boxed message
    self._log(RESULT_LEVEL, boxed_message, args, **kwargs)

    # Restore original formatters
    for handler, original in zip(self.handlers, original_formatters):
        handler.setFormatter(original)

# Attach the method to Logger class
logging.Logger.result = test_result

# Create a single logger instance
logger = logging.getLogger("order_logger")
logger.setLevel(logging.INFO)

# Prevent duplicate handlers
if not any(isinstance(h, logging.StreamHandler) for h in logger.handlers):
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(
        "[%(asctime)s] [%(levelname)s] %(message)s",
        "%Y-%m-%d %H:%M:%S"
    ))
    logger.addHandler(console_handler)

