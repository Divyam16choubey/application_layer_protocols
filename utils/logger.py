"""Shared coloured logging utility for all protocol modules."""
import logging, sys

COLOURS = {"DEBUG":"\033[36m","INFO":"\033[32m","WARNING":"\033[33m","ERROR":"\033[31m","CRITICAL":"\033[35m","RESET":"\033[0m"}

class ColouredFormatter(logging.Formatter):
    def format(self, record):
        c = COLOURS.get(record.levelname, COLOURS["RESET"])
        record.levelname = f"{c}{record.levelname}{COLOURS['RESET']}"
        return logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", datefmt="%H:%M:%S").format(record)

def get_logger(name, level=logging.DEBUG):
    """Return a named logger with coloured console output."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        h = logging.StreamHandler(sys.stdout)
        h.setLevel(level)
        h.setFormatter(ColouredFormatter())
        logger.addHandler(h)
    logger.setLevel(level)
    return logger
